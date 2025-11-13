import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import csv
from datetime import datetime, timedelta
import heapq
from dataclasses import dataclass, asdict
from typing import List
import random
import time
import os

@dataclass
class Patient:
    """Patient data structure with cardiac metrics"""
    patient_id: str
    name: str
    age: int
    heart_rate: int  # bpm
    systolic_bp: int  # mmHg
    diastolic_bp: int  # mmHg
    cholesterol: int  # mg/dL
    blood_sugar: int  # mg/dL
    chest_pain: int  # 0-3 scale
    previous_heart_issues: bool
    arrival_time: str
    waiting_minutes: float = 0
    
    def calculate_severity_score(self) -> float:
        
        score = 0
        
        if self.heart_rate < 60:
            score += 15  # Bradycardia
        elif self.heart_rate > 100:
            score += min(20, (self.heart_rate - 100) / 2)  # Tachycardia
        if self.systolic_bp > 180 or self.diastolic_bp > 120:
            score += 25  # Hypertensive crisis
        elif self.systolic_bp > 140 or self.diastolic_bp > 90:
            score += 15  # Hypertension
        if self.cholesterol > 240:
            score += 10
        elif self.cholesterol > 200:
            score += 5
        if self.blood_sugar > 180:
            score += 10
        elif self.blood_sugar < 70:
            score += 8
        score += self.chest_pain * 10
        if self.age > 65:
            score += 8
        elif self.age > 50:
            score += 5        
        if self.previous_heart_issues:
            score += 10
        
        return min(score, 100)  # Cap at 100
    
    def get_risk_category(self) -> str:
        """Categorize patient risk level"""
        score = self.calculate_severity_score()
        if score >= 70:
            return "CRITICAL"
        elif score >= 50:
            return "HIGH"
        elif score >= 30:
            return "MODERATE"
        else:
            return "LOW"
    
    def estimate_consultation_time(self) -> int:
        """Estimate time needed with doctor (in minutes)"""
        score = self.calculate_severity_score()
        if score >= 70:
            return 25  # Critical cases
        elif score >= 50:
            return 20  # High risk
        elif score >= 30:
            return 15  # Moderate
        else:
            return 10  # Low risk


class PriorityQueueWithAging:
    def __init__(self):
        self.queue: List = []
        self.aging_factor = 0.5  
        
    def add_patient(self, patient: Patient):
       
        severity = patient.calculate_severity_score()
        waiting_time = patient.waiting_minutes
        priority = 100 - severity - (waiting_time * self.aging_factor)
        heapq.heappush(self.queue, (priority, patient.arrival_time, patient))
    
    def get_next_patient(self) -> Patient:
        
        if self.queue:
            _, _, patient = heapq.heappop(self.queue)
            return patient
        return None
    
    def update_waiting_times(self, elapsed_minutes: float):
        
        updated_queue = []
        for priority, arrival, patient in self.queue:
            patient.waiting_minutes += elapsed_minutes
            severity = patient.calculate_severity_score()
            new_priority = 100 - severity - (patient.waiting_minutes * self.aging_factor)
            updated_queue.append((new_priority, arrival, patient))
        
        self.queue = updated_queue
        heapq.heapify(self.queue)
    
    def peek_queue(self) -> List[Patient]:
      
        return [patient for _, _, patient in sorted(self.queue)]
    
    def size(self) -> int:
     
        return len(self.queue)
    
    def is_empty(self) -> bool:
       
        return len(self.queue) == 0


class CardiacQueueManager(tk.Tk):
    def __init__(self):
        super().__init__()
        os.makedirs("patient_data", exist_ok=True)
        self.title("Cardiac Hospital OPD Queue Manager")
        self.geometry("1000x700")
        self.configure(bg="#f0f0f0")
        
        self.queue = PriorityQueueWithAging()
        self.all_patients = []
        self.processed_patients = []
        self.batch_index = 0  # Track which batch to add next
        self.all_simulated_patients = self.prepare_simulated_patients()
        
        self.setup_ui()
        
    def setup_ui(self):
        
    
        title_frame = tk.Frame(self, bg="#2c3e50", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(
            title_frame,
            text="Cardiac Hospital OPD Queue Manager",
            font=("Helvetica", 18, "bold"),
            fg="white",
            bg="#2c3e50"
        ).pack(pady=15)
        
        
        main_container = tk.Frame(self, bg="#f0f0f0")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        left_panel = tk.LabelFrame(
            main_container,
            text="Add Patient",
            font=("Helvetica", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.create_patient_form(left_panel)
        
        right_panel = tk.LabelFrame(
            main_container,
            text="Patient Queue",
            font=("Helvetica", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.create_queue_display(right_panel)
        
    def create_patient_form(self, parent):
        
        canvas = tk.Canvas(parent, bg="white")
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        fields = [
            ("Patient ID:", "patient_id", "entry"),
            ("Name:", "name", "entry"),
            ("Age:", "age", "entry"),
            ("Heart Rate (bpm):", "heart_rate", "entry"),
            ("Systolic BP (mmHg):", "systolic_bp", "entry"),
            ("Diastolic BP (mmHg):", "diastolic_bp", "entry"),
            ("Cholesterol (mg/dL):", "cholesterol", "entry"),
            ("Blood Sugar (mg/dL):", "blood_sugar", "entry"),
            ("Chest Pain (0-3):", "chest_pain", "entry"),
            ("Previous Heart Issues:", "previous_issues", "checkbox"),
        ]
        
        self.form_vars = {}
        
        for i, (label, var_name, field_type) in enumerate(fields):
            tk.Label(
                scrollable_frame,
                text=label,
                font=("Helvetica", 10),
                bg="white",
                anchor="w"
            ).grid(row=i, column=0, sticky="w", pady=5, padx=5)
            
            if field_type == "entry":
                var = tk.StringVar()
                entry = tk.Entry(scrollable_frame, textvariable=var, width=25)
                entry.grid(row=i, column=1, pady=5, padx=5)
                self.form_vars[var_name] = var
            elif field_type == "checkbox":
                var = tk.BooleanVar()
                check = tk.Checkbutton(scrollable_frame, variable=var, bg="white")
                check.grid(row=i, column=1, pady=5, padx=5, sticky="w")
                self.form_vars[var_name] = var
        
        # Buttons
        btn_frame = tk.Frame(scrollable_frame, bg="white")
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=15)
        
        tk.Button(
            btn_frame,
            text="Add to Queue",
            command=self.add_patient,
            bg="#27ae60",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Clear Form",
            command=self.clear_form,
            bg="#95a5a6",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="🎲 Add 3 Patients",
            command=self.add_batch_patients,
            bg="#e74c3c",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_queue_display(self, parent):
      
        info_frame = tk.Frame(parent, bg="white")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.queue_size_label = tk.Label(
            info_frame,
            text="Patients in Queue: 0",
            font=("Helvetica", 10, "bold"),
            bg="white"
        )
        self.queue_size_label.pack(side=tk.LEFT)
        
        # Queue display
        self.queue_text = scrolledtext.ScrolledText(
            parent,
            height=20,
            width=50,
            font=("Courier", 9),
            bg="#ecf0f1"
        )
        self.queue_text.pack(fill=tk.BOTH, expand=True)
        
        # Control buttons
        btn_frame = tk.Frame(parent, bg="white")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(
            btn_frame,
            text="Next Patient",
            command=self.process_next_patient,
            bg="#3498db",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Refresh Queue",
            command=self.refresh_queue_display,
            bg="#f39c12",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Save Data",
            command=self.save_data,
            bg="#9b59b6",
            fg="white",
            font=("Helvetica", 10, "bold"),
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
    def prepare_simulated_patients(self):
       
        return [
            # BATCH 1: Mix of CRITICAL and MODERATE
            {
                "patient_id": "P001",
                "name": "Robert Martinez",
                "age": 72,
                "heart_rate": 115,
                "systolic_bp": 195,
                "diastolic_bp": 125,
                "cholesterol": 260,
                "blood_sugar": 190,
                "chest_pain": 3,
                "previous_heart_issues": True,
            },
            {
                "patient_id": "P002",
                "name": "Emily Davis",
                "age": 35,
                "heart_rate": 105,
                "systolic_bp": 125,
                "diastolic_bp": 80,
                "cholesterol": 190,
                "blood_sugar": 95,
                "chest_pain": 0,
                "previous_heart_issues": False,
            },
            {
                "patient_id": "P003",
                "name": "James Anderson",
                "age": 55,
                "heart_rate": 52,
                "systolic_bp": 145,
                "diastolic_bp": 88,
                "cholesterol": 210,
                "blood_sugar": 125,
                "chest_pain": 1,
                "previous_heart_issues": False,
            },
            # BATCH 2: HIGH and LOW patients
            {
                "patient_id": "P004",
                "name": "Sarah Johnson",
                "age": 68,
                "heart_rate": 145,
                "systolic_bp": 185,
                "diastolic_bp": 115,
                "cholesterol": 245,
                "blood_sugar": 165,
                "chest_pain": 3,
                "previous_heart_issues": True,
            },
            {
                "patient_id": "P005",
                "name": "Kevin Taylor",
                "age": 42,
                "heart_rate": 78,
                "systolic_bp": 130,
                "diastolic_bp": 82,
                "cholesterol": 205,
                "blood_sugar": 110,
                "chest_pain": 0,
                "previous_heart_issues": False,
            },
            {
                "patient_id": "P006",
                "name": "Michael Chen",
                "age": 58,
                "heart_rate": 105,
                "systolic_bp": 160,
                "diastolic_bp": 100,
                "cholesterol": 235,
                "blood_sugar": 175,
                "chest_pain": 2,
                "previous_heart_issues": True,
            },
            # BATCH 3: MODERATE and HIGH patients
            {
                "patient_id": "P007",
                "name": "Patricia Williams",
                "age": 70,
                "heart_rate": 98,
                "systolic_bp": 155,
                "diastolic_bp": 95,
                "cholesterol": 250,
                "blood_sugar": 140,
                "chest_pain": 2,
                "previous_heart_issues": False,
            },
            {
                "patient_id": "P008",
                "name": "Linda Brown",
                "age": 52,
                "heart_rate": 88,
                "systolic_bp": 148,
                "diastolic_bp": 92,
                "cholesterol": 215,
                "blood_sugar": 135,
                "chest_pain": 1,
                "previous_heart_issues": True,
            },
            {
                "patient_id": "P009",
                "name": "Jennifer Lee",
                "age": 38,
                "heart_rate": 72,
                "systolic_bp": 118,
                "diastolic_bp": 78,
                "cholesterol": 185,
                "blood_sugar": 100,
                "chest_pain": 0,
                "previous_heart_issues": False,
            },
            # BATCH 4: Mix of all levels
            {
                "patient_id": "P010",
                "name": "David Wilson",
                "age": 48,
                "heart_rate": 92,
                "systolic_bp": 138,
                "diastolic_bp": 85,
                "cholesterol": 245,
                "blood_sugar": 185,
                "chest_pain": 1,
                "previous_heart_issues": False,
            },
            {
                "patient_id": "P011",
                "name": "Thomas Garcia",
                "age": 45,
                "heart_rate": 85,
                "systolic_bp": 135,
                "diastolic_bp": 84,
                "cholesterol": 195,
                "blood_sugar": 62,
                "chest_pain": 1,
                "previous_heart_issues": False,
            },
            {
                "patient_id": "P012",
                "name": "Maria Rodriguez",
                "age": 47,
                "heart_rate": 125,
                "systolic_bp": 142,
                "diastolic_bp": 90,
                "cholesterol": 220,
                "blood_sugar": 150,
                "chest_pain": 2,
                "previous_heart_issues": True,
            },
        ]
    
    def add_batch_patients(self):
       
        if self.batch_index >= len(self.all_simulated_patients):
            messagebox.showinfo(
                "All Patients Added",
                "All 12 simulated patients have been added!\n\n"
                "Now process them with 'Next Patient'\n"
                "to see aging in action as they wait."
            )
            return
        
        # Get next batch of 3 patients
        batch_start = self.batch_index
        batch_end = min(self.batch_index + 3, len(self.all_simulated_patients))
        batch_patients = self.all_simulated_patients[batch_start:batch_end]
        
        base_time = datetime.now()
        added_names = []
        
        for patient_data in batch_patients:
            patient = Patient(
                patient_id=patient_data["patient_id"],
                name=patient_data["name"],
                age=patient_data["age"],
                heart_rate=patient_data["heart_rate"],
                systolic_bp=patient_data["systolic_bp"],
                diastolic_bp=patient_data["diastolic_bp"],
                cholesterol=patient_data["cholesterol"],
                blood_sugar=patient_data["blood_sugar"],
                chest_pain=patient_data["chest_pain"],
                previous_heart_issues=patient_data["previous_heart_issues"],
                arrival_time=base_time.strftime("%Y-%m-%d %H:%M:%S"),
                waiting_minutes=0
            )
            
            self.queue.add_patient(patient)
            self.all_patients.append(patient)
            added_names.append(f"{patient.name} ({patient.get_risk_category()})")
        
        self.batch_index = batch_end
        batch_number = (batch_start // 3) + 1
        
        messagebox.showinfo(
            f"Batch {batch_number} Added",
            f"Added 3 patients:\n\n" + "\n".join(added_names) + 
            f"\n\nBatches added: {batch_number}/4\n"
            f"Total in queue: {self.queue.size()}\n\n"
            "💡 TIP: Process some patients with\n"
            "'Next Patient' before adding more\n"
            "to see aging effect on waiting patients!"
        )
        
        self.refresh_queue_display()
    
    def simulate_patients(self):
        
        messagebox.showinfo(
            "Batch Simulation Mode",
            "Use the 'Add 3 Patients' button\n"
            "to add patients in batches!\n\n"
            "This allows you to:\n"
            "1. Add 3 patients (Batch 1)\n"
            "2. Process some patients\n"
            "3. Add 3 more patients (Batch 2)\n"
            "4. See aging in action!\n\n"
            "Repeat 4 times to add all 12 patients."
        )
    
    def add_patient(self):
        try:
            patient = Patient(
                patient_id=self.form_vars["patient_id"].get().strip(),
                name=self.form_vars["name"].get().strip(),
                age=int(self.form_vars["age"].get()),
                heart_rate=int(self.form_vars["heart_rate"].get()),
                systolic_bp=int(self.form_vars["systolic_bp"].get()),
                diastolic_bp=int(self.form_vars["diastolic_bp"].get()),
                cholesterol=int(self.form_vars["cholesterol"].get()),
                blood_sugar=int(self.form_vars["blood_sugar"].get()),
                chest_pain=int(self.form_vars["chest_pain"].get()),
                previous_heart_issues=self.form_vars["previous_issues"].get(),
                arrival_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            if not (0 <= patient.chest_pain <= 3):
                raise ValueError("Chest pain must be 0-3")
            
            self.queue.add_patient(patient)
            self.all_patients.append(patient)
            
            severity = patient.calculate_severity_score()
            risk = patient.get_risk_category()
            time_needed = patient.estimate_consultation_time()
            
            messagebox.showinfo(
                "Patient Added",
                f"Patient: {patient.name}\n"
                f"Risk Level: {risk}\n"
                f"Severity Score: {severity:.1f}/100\n"
                f"Est. Consultation Time: {time_needed} min"
            )
            
            self.clear_form()
            self.refresh_queue_display()
            
        except ValueError as e:
            messagebox.showerror("Input Error", f"Please check your inputs:\n{str(e)}")
    
    def clear_form(self):
        
        for var_name, var in self.form_vars.items():
            if isinstance(var, tk.BooleanVar):
                var.set(False)
            else:
                var.set("")
    
    def refresh_queue_display(self):
        
        self.queue_text.delete(1.0, tk.END)
        self.queue_size_label.config(text=f"Patients in Queue: {self.queue.size()}")
        
        if self.queue.is_empty():
            self.queue_text.insert(tk.END, "No patients in queue")
            return
        
        patients = self.queue.peek_queue()
        
        for i, patient in enumerate(patients, 1):
            severity = patient.calculate_severity_score()
            risk = patient.get_risk_category()
            time_needed = patient.estimate_consultation_time()
            
            self.queue_text.insert(
                tk.END,
                f"{i}. {patient.name} (ID: {patient.patient_id})\n"
                f"   Risk: {risk} | Severity: {severity:.1f}/100\n"
                f"   Waiting: {patient.waiting_minutes:.0f} min\n"
                f"   Est. Time: {time_needed} min\n"
                f"   HR: {patient.heart_rate} | BP: {patient.systolic_bp}/{patient.diastolic_bp}\n"
                f"{'-'*50}\n"
            )
    
    def process_next_patient(self):
       
        if self.queue.is_empty():
            messagebox.showinfo("Queue Empty", "No patients in queue")
            return
        
        patient = self.queue.get_next_patient()
        time_needed = patient.estimate_consultation_time()
        
        # Update waiting times for remaining patients (THIS IS THE AGING MECHANISM)
        self.queue.update_waiting_times(time_needed)
        
        self.processed_patients.append(patient)
        
        messagebox.showinfo(
            "Patient Called",
            f"Now seeing: {patient.name}\n"
            f"Risk: {patient.get_risk_category()}\n"
            f"Consultation Time: {time_needed} minutes\n\n"
            f"⏰ All remaining patients' waiting times\n"
            f"increased by {time_needed} minutes!\n"
            f"(Check queue to see aging effect)"
        )
        
        self.refresh_queue_display()
    
    def save_data(self):
        
        try:
            with open(r"patient_data\patients_data.json", "w") as f:
                json.dump(
                    {
                        "all_patients": [asdict(p) for p in self.all_patients],
                        "processed": [asdict(p) for p in self.processed_patients]
                    },
                    f,
                    indent=2
                )
            
            with open(r"patient_data\patients_data.csv", "w", newline="") as f:
                if self.all_patients:
                    writer = csv.DictWriter(f, fieldnames=asdict(self.all_patients[0]).keys())
                    writer.writeheader()
                    for patient in self.all_patients:
                        writer.writerow(asdict(patient))
            
            messagebox.showinfo("Success", "Data saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data:\n{str(e)}")


if __name__ == "__main__":
    app = CardiacQueueManager()
    app.mainloop()