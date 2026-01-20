import tkinter as tk
from tkinter import messagebox
import requests
import html
import random

class TriviaApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # --- Modern Window Setup ---
        self.title("Trivia Master")
        self.geometry("900x700")
        self.configure(bg="#2f3542")

        # --- CHANGE ICON ---
        try:
            icon_image = tk.PhotoImage(file="NERD!.png")
            self.iconphoto(False, icon_image)
        except Exception as e:
            print("Could not load icon. Make sure NERD!.png is in the folder!")

        # --- Game Variables ---
        self.username = ""
        self.score = 0
        self.question_index = 0
        self.total_questions = 10
        self.questions_data = []
        self.current_correct_answer = ""
        self.answer_buttons = [] 
        self.selected_category_id = 0 

        # --- Category Data ---
        self.categories = {
            "General Knowledge": 9, "Video Games": 15, "Science & Nature": 17,
            "Computers": 18, "Mathematics": 19, "Mythology": 20,
            "Sports": 21, "Geography": 22, "History": 23,
            "Animals": 27, "Vehicles": 28, "Anime & Manga": 31
        }

        # --- Main Container ---
        self.wrapper = tk.Frame(self, bg="#47004c")
        self.wrapper.pack(fill="both", expand=True)

        self.show_login_screen()

        # --- Button with Hover Effect ---
    def create_modern_button(self, parent, text, bg_color, command, width=20):
        btn = tk.Button(
            parent, text=text, font=("Segoe UI", 12, "bold"), 
            bg=bg_color, fg="white", 
            activebackground="white", activeforeground=bg_color,
            relief="flat", bd=0, width=width, height=2, cursor="hand2",
            command=command
        )
        
        # Hover Animation Logic
        def on_enter(e):
            if btn['state'] != 'disabled': 
                btn['bg'] = "#ffffff" 
                btn['fg'] = bg_color 
            
        def on_leave(e):
            if btn['state'] != 'disabled':
                btn['bg'] = bg_color
                btn['fg'] = "white"

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    def clear_screen(self):
        for widget in self.wrapper.winfo_children():
            widget.destroy()

    # ==========================
    # SCREEN 1: LOGIN
    # ==========================
    def show_login_screen(self):
        self.clear_screen()
        
        card = tk.Frame(self.wrapper, bg="white", padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="TRIVIA MASTER", font=("Segoe UI", 30, "bold"), 
                 bg="white", fg="#3c2f42").pack(pady=(0, 10))
        
        tk.Label(card, text="Test your knowledge!", font=("Segoe UI", 12), 
                 bg="white", fg="gray").pack(pady=(0, 30))

        tk.Label(card, text="ENTER PLAYER NAME", font=("Segoe UI", 10, "bold"), 
                 bg="white", fg="#57606f").pack(anchor="w")
        
        self.name_entry = tk.Entry(card, font=("Segoe UI", 14), width=25, bd=2, relief="solid")
        self.name_entry.pack(pady=(5, 30), ipady=5)

        btn = self.create_modern_button(card, "START JOURNEY ➤", "#3742fa", self.save_user_and_continue, width=25)
        btn.pack()

    def save_user_and_continue(self):
        name = self.name_entry.get()
        if name.strip() != "":
            self.username = name
            self.show_category_screen()
        else:
            messagebox.showwarning("Oops", "Name cannot be empty!")

    # ==========================
    # SCREEN 2: CATEGORY SELECT
    # ==========================
    def show_category_screen(self):
        self.clear_screen()

        card = tk.Frame(self.wrapper, bg="white", padx=30, pady=30)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="SELECT TOPIC", font=("Segoe UI", 24, "bold"), 
                 bg="white", fg="#2f3542").pack(pady=(0, 20))

        grid_frame = tk.Frame(card, bg="white")
        grid_frame.pack()

        row, col = 0, 0
        colors = ["#ff4757", "#2ed573", "#ffa502", "#3742fa", "#5352ed", "#1e90ff"]

        for i, (name, category_id) in enumerate(self.categories.items()):
            color = colors[i % len(colors)]
            btn = self.create_modern_button(
                grid_frame, name, color, 
                lambda cid=category_id: self.save_category_and_continue(cid), 
                width=18
            )
            btn.grid(row=row, column=col, padx=5, pady=5)
            
            col += 1
            if col > 2:
                col = 0
                row += 1

    def save_category_and_continue(self, category_id):
        self.selected_category_id = category_id
        self.show_difficulty_menu()

    # ==========================
    # SCREEN 3: DIFFICULTY
    # ==========================
    def show_difficulty_menu(self):
        self.clear_screen()

        card = tk.Frame(self.wrapper, bg="white", padx=50, pady=50)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="DIFFICULTY LEVEL", font=("Segoe UI", 24, "bold"), 
                 bg="white", fg="#2f3542").pack(pady=(0, 30))

        self.create_modern_button(card, "EASY (Noob)", "#2ed573", lambda: self.start_game("easy"), width=25).pack(pady=10)
        self.create_modern_button(card, "MEDIUM (Pro)", "#ffa502", lambda: self.start_game("medium"), width=25).pack(pady=10)
        self.create_modern_button(card, "HARD (Legend)", "#ff4757", lambda: self.start_game("hard"), width=25).pack(pady=10)

    # ==========================
    # LOGIC: FETCH DATA
    # ==========================
    def start_game(self, difficulty):
        self.wrapper.configure(cursor="watch")
        self.update()
        
        url = f"https://opentdb.com/api.php?amount={self.total_questions}&category={self.selected_category_id}&difficulty={difficulty}&type=multiple"
        
        try:
            response = requests.get(url)
            data = response.json()
            
            if data["response_code"] == 0:
                self.questions_data = data["results"]
                self.score = 0
                self.question_index = 0
                self.wrapper.configure(cursor="")
                self.show_quiz_screen()
            else:
                self.wrapper.configure(cursor="")
                messagebox.showerror("Error", "Not enough questions found!\nTry a different setting.")
                self.show_difficulty_menu()
        except Exception as e:
            self.wrapper.configure(cursor="")
            messagebox.showerror("Error", f"Connection failed: {e}")

    # ==========================
    # SCREEN 4: GAMEPLAY
    # ==========================
    
    def confirm_quit(self):
        answer = messagebox.askyesno("Quit Quiz?", "Are you sure you want to quit?\nYour current progress will be lost.")
        if answer:
            self.show_category_screen()

    def show_quiz_screen(self):
        self.clear_screen()

        if self.question_index >= self.total_questions:
            self.show_results_screen()
            return

        # Data Prep
        q_data = self.questions_data[self.question_index]
        question_text = html.unescape(q_data["question"])
        self.current_correct_answer = html.unescape(q_data["correct_answer"])
        incorrect = [html.unescape(ans) for ans in q_data["incorrect_answers"]]
        all_answers = incorrect + [self.current_correct_answer]
        random.shuffle(all_answers)

        # -- UI --
        header = tk.Frame(self.wrapper, bg="#402f42", height=60)
        header.pack(fill="x")
        
        tk.Label(header, text=f"PLAYER: {self.username.upper()}", font=("Segoe UI", 12, "bold"), 
                 bg="#2f3542", fg="#ced6e0").pack(side="left", padx=20, pady=15)
        tk.Label(header, text=f"SCORE: {self.score}", font=("Segoe UI", 12, "bold"), 
                 bg="#2f3542", fg="#2ed573").pack(side="right", padx=20, pady=15)

        # Progress Bar
        progress_per = (self.question_index + 1) / self.total_questions
        tk.Frame(self.wrapper, bg="#2ed573", height=5, width=900*progress_per).place(x=0, y=55)

        # Comfirm Quit button
        quit_btn = tk.Button(self.wrapper, text="⬅ CHANGE TOPIC", font=("Segoe UI", 10, "bold"),
                             bg="#2f3542", fg="#ff4757", activebackground="#2f3542", activeforeground="white",
                             bd=0, cursor="hand2", command=self.confirm_quit)
        quit_btn.place(x=20, y=70)

        # Main Question Card
        card = tk.Frame(self.wrapper, bg="white", padx=40, pady=40)
        card.place(relx=0.5, rely=0.55, anchor="center")

        tk.Label(card, text=f"Question {self.question_index + 1}", font=("Segoe UI", 10, "bold"), 
                 bg="white", fg="gray").pack(pady=(0, 10))
        
        tk.Label(card, text=question_text, font=("Segoe UI", 18, "bold"), 
                 bg="white", fg="#2f3542", wraplength=600, justify="center").pack(pady=(0, 30))

        # Answers Grid
        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack()

        self.answer_buttons = []
        for i, ans in enumerate(all_answers):
            btn = tk.Button(btn_frame, text=ans, font=("Segoe UI", 12), width=30, height=2,
                            bg="#f1f2f6", fg="black", relief="flat")
            
            btn.config(command=lambda b=btn, a=ans: self.check_answer(b, a))
            
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#dfe4ea"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#f1f2f6"))
            
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=10, pady=10)
            
            self.answer_buttons.append(btn)

    def check_answer(self, clicked_btn, user_answer):
        # Disable all answer buttons
        for btn in self.answer_buttons:
            btn.config(state="disabled", cursor="arrow")
            btn.unbind("<Enter>")
            btn.unbind("<Leave>")

        # Check logic
        if user_answer == self.current_correct_answer:
            self.score += 10 
            clicked_btn.config(bg="#2ed573", fg="white") # Green
        else:
            clicked_btn.config(bg="#ff4757", fg="white") # Red
            for btn in self.answer_buttons:
                if btn.cget("text") == self.current_correct_answer:
                    btn.config(bg="#2ed573", fg="white") # Green

        # Show Next Button
        if self.question_index < self.total_questions - 1:
            btn_text = "NEXT QUESTION ➤"
        else:
            btn_text = "FINISH QUIZ ➤"

        next_btn = self.create_modern_button(
            self.wrapper, btn_text, "#3742fa", self.next_question, width=25
        )
        next_btn.place(relx=0.5, rely=0.9, anchor="center")

    def next_question(self):
        self.question_index += 1
        self.show_quiz_screen()

    # ==========================
    # SCREEN 5: RESULTS
    # ==========================
    def show_results_screen(self):
        self.clear_screen()

        card = tk.Frame(self.wrapper, bg="white", padx=60, pady=60)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="QUIZ COMPLETED!", font=("Segoe UI", 28, "bold"), 
                 bg="white", fg="#2f3542").pack(pady=(0, 20))
        
        final_score = f"{self.score} / {self.total_questions * 10}"
        tk.Label(card, text="Final Score", font=("Segoe UI", 12), bg="white", fg="gray").pack()
        tk.Label(card, text=final_score, font=("Segoe UI", 40, "bold"), bg="white", fg="#3742fa").pack(pady=10)

        self.create_modern_button(card, "PLAY AGAIN ⟳", "#2ed573", self.show_category_screen, width=20).pack(pady=20)
        self.create_modern_button(card, "EXIT", "#ff4757", self.destroy, width=20).pack()

if __name__ == "__main__":
    app = TriviaApp()
    app.mainloop()