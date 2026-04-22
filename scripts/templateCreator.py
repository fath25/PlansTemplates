import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import csv

class LatexGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Engineering LaTeX Generator")

        self.test_cases = []

        self.create_main_ui()

    # =========================
    # MAIN UI
    # =========================
    def create_main_ui(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Project (e.g. Sensor Debugging)").grid(row=0, column=0, sticky="w")
        self.project = ttk.Entry(frame, width=50)
        self.project.grid(row=0, column=1)

        ttk.Label(frame, text="Author").grid(row=1, column=0, sticky="w")
        self.author = ttk.Entry(frame, width=50)
        self.author.grid(row=1, column=1)

        ttk.Label(frame, text="Version").grid(row=2, column=0, sticky="w")
        self.version = ttk.Entry(frame, width=50)
        self.version.grid(row=2, column=1)

        ttk.Button(frame, text="➕ Add Test Case", command=self.open_testcase_window).grid(row=3, column=0, pady=10)
        ttk.Button(frame, text="📄 Generate LaTeX", command=self.generate_latex).grid(row=3, column=1)

        self.test_list = tk.Listbox(frame, width=70, height=10)
        self.test_list.grid(row=4, column=0, columnspan=2, pady=10)

    # =========================
    # TEST CASE WINDOW
    # =========================
    def open_testcase_window(self):
        win = tk.Toplevel(self.root)
        win.title("Test Case Editor")

        canvas = tk.Canvas(win)
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        entries = {}
        images = []
        csv_data = []

        def add_field(label, help_text):
            row = len(entries) * 2
            ttk.Label(scroll_frame, text=label).grid(row=row, column=0, sticky="w")
            ttk.Label(scroll_frame, text=help_text, foreground="gray").grid(row=row+1, column=0, sticky="w")
            text = tk.Text(scroll_frame, height=3, width=70)
            text.grid(row=row, column=1, rowspan=2)
            entries[label] = text

        # Fields with guidance
        add_field("Test ID", "Unique identifier (e.g. ADC-Noise-001)")
        add_field("Date", "YYYY-MM-DD")
        add_field("Problem", "What is wrong? Be precise and factual.")
        add_field("Hypothesis", "What do you think is causing the issue?")
        add_field("Independent Variable", "What you change")
        add_field("Dependent Variable", "What you measure")
        add_field("Controlled Variables", "What must remain constant")
        add_field("Change Description", "Exact modification performed")
        add_field("Procedure", "Step-by-step instructions (reproducible!)")
        add_field("Results (FACT)", "RAW DATA ONLY. No interpretation.")
        add_field("Observations (FACT)", "Only what you saw/measured.")
        add_field("Analysis (INTERPRETATION)", "Explain the meaning of results.")
        add_field("Conclusion", "Did hypothesis hold?")
        add_field("Next Steps", "What should be done next?")
        add_field("Guidelines for Others", "Instructions if someone else performs this test.")

        # Image handling
        def add_image():
            file_paths = filedialog.askopenfilenames(filetypes=[("Images", "*.png *.jpg *.jpeg")])
            for path in file_paths:
                images.append(path)

        ttk.Button(scroll_frame, text="🖼 Add Images", command=add_image).grid(row=100, column=1, sticky="w")

        # CSV import
        def import_csv():
            file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
            if file_path:
                with open(file_path, newline='') as f:
                    reader = csv.reader(f)
                    csv_data.clear()
                    csv_data.extend(list(reader))
                messagebox.showinfo("CSV Imported", "Results table loaded!")

        ttk.Button(scroll_frame, text="📊 Import CSV (Results Table)", command=import_csv).grid(row=101, column=1, sticky="w")

        def save_testcase():
            data = {k: v.get("1.0", "end").strip() for k, v in entries.items()}
            data["images"] = images.copy()
            data["csv"] = csv_data.copy()

            self.test_cases.append(data)
            self.test_list.insert(tk.END, data["Test ID"])
            win.destroy()

        ttk.Button(scroll_frame, text="💾 Save Test Case", command=save_testcase).grid(row=102, column=1)

    # =========================
    # LATEX GENERATION
    # =========================
    def generate_latex(self):
        latex = self.build_latex()

        file_path = filedialog.asksaveasfilename(defaultextension=".tex")
        if file_path:
            with open(file_path, "w") as f:
                f.write(latex)
            messagebox.showinfo("Success", "LaTeX file generated!")

    def build_latex(self):
        header = r"""
\documentclass[a4paper,11pt]{article}
\usepackage[margin=1in]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}

\begin{document}

\section*{Metadata}
Project: %s \\
Author: %s \\
Version: %s \\

""" % (self.project.get(), self.author.get(), self.version.get())

        body = ""

        for tc in self.test_cases:
            body += "\n\\section*{Test Case: %s}\n" % tc["Test ID"]

            for key in [
                "Problem", "Hypothesis",
                "Change Description", "Procedure",
                "Results (FACT)", "Observations (FACT)",
                "Analysis (INTERPRETATION)",
                "Conclusion", "Next Steps", "Guidelines for Others"
            ]:
                body += "\\subsection*{%s}\n%s\n" % (key, tc.get(key, ""))

            # Variables table
            body += r"""
\subsection*{Variables}
\begin{tabular}{ll}
\toprule
Type & Description \\
\midrule
Independent & %s \\
Dependent & %s \\
Controlled & %s \\
\bottomrule
\end{tabular}
""" % (
                tc.get("Independent Variable", ""),
                tc.get("Dependent Variable", ""),
                tc.get("Controlled Variables", "")
            )

            # CSV table
            if tc["csv"]:
                body += "\n\\subsection*{Results Table}\n\\begin{tabular}{%s}\n" % ("l" * len(tc["csv"][0]))
                for row in tc["csv"]:
                    body += " & ".join(row) + " \\\\\n"
                body += "\\end{tabular}\n"

            # Images
            if tc["images"]:
                body += "\n\\subsection*{Visual Aids}\n"
                for img in tc["images"]:
                    filename = os.path.basename(img)
                    body += r"""
\begin{figure}[h]
\centering
\includegraphics[width=0.8\linewidth]{%s}
\caption{Visual aid}
\end{figure}
""" % filename

        footer = "\n\\end{document}"

        return header + body + footer


# =========================
# RUN
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = LatexGeneratorApp(root)
    root.mainloop()