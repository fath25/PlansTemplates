import csv
import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk


LATEX_STATIC_PREAMBLE = r"""\documentclass[11pt, a4paper]{article}

% ============================================================
%  PACKAGES
% ============================================================
\usepackage[top=2.5cm, bottom=2.5cm, left=2.5cm, right=2.5cm]{geometry}
\usepackage{booktabs}       % \toprule, \midrule, \bottomrule
\usepackage{array}          % extended column specifiers
\usepackage{tabularx}       % auto-width X columns
\usepackage{xcolor}         % colour definitions
\usepackage{graphicx}       % \includegraphics
\usepackage{hyperref}       % clickable cross-references
\usepackage{fancyhdr}       % header / footer
\usepackage{titlesec}       % section title formatting
\usepackage{enumitem}       % list customisation
\usepackage{mdframed}       % framed / shaded boxes
\usepackage{amssymb}        % \square, \boxtimes for checklists
\usepackage{microtype}      % typography optimisation
\usepackage{parskip}        % paragraph spacing, no indent
\usepackage{lastpage}       % \pageref{LastPage}
\usepackage{verbatim}       % verbatim code blocks

% ============================================================
%  DOCUMENT METADATA
%  Edit these seven commands to configure the entire document.
% ============================================================
"""


LATEX_STATIC_POST_METADATA = r"""

% ============================================================
%  COLOUR PALETTE
% ============================================================
\definecolor{factblue}{RGB}{0,   60, 120}   % objective facts
\definecolor{interpred}{RGB}{140,  0,   0}  % interpretations
\definecolor{headerblue}{RGB}{220, 232, 245}
\definecolor{metabg}{RGB}{248, 248, 248}
\definecolor{noteamber}{RGB}{255, 248, 220}
\definecolor{borderblue}{RGB}{70, 130, 180}
\definecolor{bordergray}{RGB}{160, 160, 160}

% ============================================================
%  HYPERREF
% ============================================================
\hypersetup{
    colorlinks = true,
    linkcolor  = factblue,
    urlcolor   = factblue,
    citecolor  = factblue,
    pdftitle   = {\DocTitle},
    pdfauthor  = {\DocAuthor},
    pdfsubject = {\DocProject},
}

% ============================================================
%  PAGE STYLE
% ============================================================
\renewcommand{\arraystretch}{1.3}   % global table row height

\pagestyle{fancy}
\fancyhf{}
\lhead{\small\textbf{\DocProject}}
\chead{\small\textit{\DocTitle}}
\rhead{\small v\DocVersion}
\lfoot{\small\DocAuthor}
\cfoot{\small\thepage\ /\ \pageref{LastPage}}
\rfoot{\small\DocDate}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0.4pt}

\fancypagestyle{plain}{%
    \fancyhf{}
    \cfoot{\small\thepage\ /\ \pageref{LastPage}}
    \renewcommand{\headrulewidth}{0pt}
    \renewcommand{\footrulewidth}{0.4pt}
}

% ============================================================
%  SECTION FORMATTING
% ============================================================
\titleformat{\section}
    {\large\bfseries\color{factblue}}{\thesection.}{0.5em}{}
    [\color{borderblue}\titlerule]

\titleformat{\subsection}
    {\normalsize\bfseries}{}{0em}{}

\titleformat{\subsubsection}
    {\small\bfseries\itshape}{}{0em}{}

% ============================================================
%  SEMANTIC COMMANDS
% ============================================================
\newcommand{\fact}[1]{%
    \textcolor{factblue}{\textbf{[FACT]}}\enspace #1}
\newcommand{\interp}[1]{%
    \textcolor{interpred}{\textit{[INTERP]}}\enspace #1}

% ============================================================
%  CUSTOM ENVIRONMENTS
% ============================================================
\newmdenv[
    backgroundcolor  = metabg,
    linecolor        = bordergray,
    linewidth        = 0.6pt,
    roundcorner      = 3pt,
    innertopmargin   = 8pt,
    innerbottommargin= 8pt,
    innerleftmargin  = 12pt,
    innerrightmargin = 12pt,
    skipabove        = 6pt,
    skipbelow        = 6pt,
]{metabox}

\newmdenv[
    backgroundcolor  = noteamber,
    linecolor        = orange,
    linewidth        = 0.6pt,
    roundcorner      = 3pt,
    innertopmargin   = 8pt,
    innerbottommargin= 8pt,
    innerleftmargin  = 12pt,
    innerrightmargin = 12pt,
    skipabove        = 6pt,
    skipbelow        = 6pt,
]{notebox}

\newmdenv[
    backgroundcolor       = white,
    linecolor             = borderblue,
    linewidth             = 1.2pt,
    roundcorner           = 4pt,
    innertopmargin        = 12pt,
    innerbottommargin     = 12pt,
    innerleftmargin       = 14pt,
    innerrightmargin      = 14pt,
    skipabove             = 10pt,
    skipbelow             = 10pt,
    frametitlebackgroundcolor = headerblue,
    frametitleaboveskip   = 5pt,
    frametitlebelowskip   = 5pt,
]{tcframe}

\newcounter{TCcounter}
\newenvironment{testcase}{%
    \stepcounter{TCcounter}%
    \begin{tcframe}[frametitle={%
        \large\bfseries Test Case \theTCcounter}]%
}{%
    \end{tcframe}%
}

\newcommand{\cbox}{\(\square\)\enspace}
\newcommand{\cboxdone}{\(\boxtimes\)\enspace}

\newcolumntype{L}[1]{>{\raggedright\arraybackslash}p{#1}}
\newcolumntype{C}[1]{>{\centering\arraybackslash}p{#1}}
\newcolumntype{R}[1]{>{\raggedleft\arraybackslash}p{#1}}

% ============================================================
\begin{document}
% ============================================================

% ============================================================
%  TITLE BLOCK
% ============================================================
\thispagestyle{plain}
\begin{center}
    {\huge\bfseries\color{factblue}\DocTitle}\\[0.5em]
    {\Large\DocProject}\\[0.3em]
    {\large System: \DocSystem}\\[0.6em]
    \textcolor{bordergray}{\rule{0.65\linewidth}{0.8pt}}
\end{center}

\vspace{0.4em}

\begin{metabox}
\begin{tabularx}{\linewidth}{@{} L{3cm} X L{3cm} X @{}}
    \textbf{Author:}      & \DocAuthor    & \textbf{Date:}    & \DocDate    \\
    \textbf{Project:}     & \DocProject   & \textbf{Version:} & \DocVersion \\
    \textbf{Document ID:} & \DocID        & \textbf{Status:}  & Draft       \\
\end{tabularx}
\end{metabox}

\vspace{0.8em}

% ============================================================
\section{Revision History}
% ============================================================
"""


LATEX_STATIC_SECTIONS_2_TO_4 = r"""

\vspace{0.8em}

% ============================================================
\section{Project \& System Overview}
% ============================================================
\textbf{System under test:}\\
[e.g., Motor controller firmware v2.3 running on STM32F4 development board]

\medskip
\textbf{Environment / configuration:}
\begin{tabularx}{\linewidth}{@{} L{4.5cm} X @{}}
    \toprule
    \textbf{Item}         & \textbf{Details} \\
    \midrule
    OS / Platform         & [e.g., Ubuntu 22.04 LTS, kernel 6.1.0] \\
    Hardware revision     & [e.g., PCB Rev C, serial \#0042] \\
    Firmware / SW version & [e.g., v2.3.1-rc2, commit \texttt{a1b2c3d}] \\
    Build flags           & [e.g., \texttt{-O2 -DNDEBUG}] \\
    Test instruments      & [e.g., Rigol DS1054Z, Fluke 87V] \\
    \bottomrule
\end{tabularx}

\medskip
\textbf{Background:}\\
[Describe the design intent and relevant domain context. Include references to
specifications, standards, or prior investigations where applicable.]

\vspace{0.8em}

% ============================================================
\section{Global Problem Statement}
% ============================================================
\begin{metabox}
\textbf{Observed symptom / failure mode:}\\
[e.g., ``The closed-loop position controller overshoots by 15--20\% when commanded
to travel more than 45\textdegree{} in less than 200\,ms. Overshoot does not occur for
moves under 30\textdegree{}. Expected behaviour: settle within \(\pm0.5\)\textdegree{} with
no overshoot.'']

\medskip
\begin{tabularx}{\linewidth}{@{} L{4cm} X @{}}
    \textbf{First observed:}     & [Date / version / conditions] \\
    \textbf{Reproducibility:}    & [Always / Intermittent / \(\approx\)X\% of cases] \\
    \textbf{Severity / impact:}  & [e.g., position error exceeds safety threshold] \\
\end{tabularx}

\medskip
\textbf{Scope of investigation:}\\
In scope:\enspace [e.g., PID gains, velocity ramp profile, encoder resolution]\\
Out of scope:\enspace [e.g., mechanical drivetrain, power electronics]

\medskip
\textbf{Success criterion:}\\
[e.g., ``Overshoot \(<\)2\% for all moves up to 90\textdegree{} at maximum slew rate,
verified over 50 consecutive runs without regression.'']
\end{metabox}

\vspace{0.8em}

% ============================================================
\section{Assumptions \& Constraints}
% ============================================================
\textbf{Assumptions}:
\begin{itemize}[leftmargin=1.8em, itemsep=2pt]
    \item [e.g., Input supply voltage is within the nominal 24\,V \(\pm\)5\% specification]
    \item [e.g., Encoder calibration is correct and drift-free over the test duration]
\end{itemize}

\medskip
\textbf{Constraints}:
\begin{itemize}[leftmargin=1.8em, itemsep=2pt]
    \item [e.g., Must not modify production hardware; test rig only]
    \item [e.g., Firmware changes must not affect the independent safety monitor task]
\end{itemize}

\vspace{0.8em}

% ============================================================
\section{Test Cases}
% ============================================================
"""


LATEX_STATIC_FOOTER = r"""

\vspace{0.8em}

% ============================================================
\section{Summary of Findings}
% ============================================================
\begin{tabularx}{\linewidth}{@{} C{1.8cm} C{2.8cm} X C{2.2cm} @{}}
    \toprule
    \textbf{Test ID} & \textbf{Status} & \textbf{Finding (one sentence)} & \textbf{Confidence} \\
    \midrule
    TC-001 & Complete     & [e.g., Integral windup is not the cause of overshoot] & High \\
    TC-002 & In Progress  & [Finding]                                             & ---  \\
    \bottomrule
\end{tabularx}

\bigskip
\textbf{Open questions:}
\begin{itemize}[leftmargin=1.8em, itemsep=2pt]
    \item [Open question 1: unresolved after all completed test cases]
    \item [Open question 2]
\end{itemize}

\bigskip
\textbf{Overall conclusion:}\\
[2--3 sentences summarising the investigation outcome and final recommendation.]

\vspace{0.8em}

% ============================================================
\section{System Change Log}
% ============================================================
\begin{tabularx}{\linewidth}{@{} C{2.2cm} C{2.8cm} C{1.8cm} L{2.8cm} X @{}}
    \toprule
    \textbf{Change ID} & \textbf{Date} & \textbf{TC Ref.} & \textbf{Author} & \textbf{Description of Change} \\
    \midrule
    CHG-001 & \today & TC-001 & [Name] & [e.g., Set \(K_i = 0\) in \texttt{params.yaml} for isolation test] \\
    CHG-002 & ---    & TC-002 & [Name] & [Description] \\
    \bottomrule
\end{tabularx}

\vspace{0.8em}

% ============================================================
\section{References}
% ============================================================
\begin{enumerate}[leftmargin=2.5em, label={[\arabic*]}, itemsep=3pt]
    \item [\r{A}str\"{o}m, K.J.\ \& H\"{a}gglund, T., \textit{PID Controllers: Theory,
          Design, and Tuning}, 2nd ed., ISA, 1995.]
    \item [Internal specification: \textit{Motor Controller Design Spec}, Rev B,
          [Your Organisation], [Year].]
    \item [Relevant standard or datasheet, e.g., IEC 61508 Functional Safety.]
\end{enumerate}

\end{document}
"""


def latex_escape(value):
    if value is None:
        return ""
    text = str(value)
    replacements = [
        ("\\", r"\\textbackslash{}"),
        ("&", r"\\&"),
        ("%", r"\\%"),
        ("$", r"\\$"),
        ("#", r"\\#"),
        ("_", r"\\_"),
        ("{", r"\\{"),
        ("}", r"\\}"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def default_test_case():
    return {
        "test_id": "",
        "date": "",
        "author": "",
        "status": "Draft",
        "priority": "Med",
        "linked_to": "",
        "problem": "",
        "hyp_if": "",
        "hyp_then": "",
        "hyp_because": "",
        "hyp_confidence": "Low",
        "hyp_based_on": "",
        "change_types": [],
        "change_desc": "",
        "change_diff": "",
        "var_independent": "",
        "var_dependent": "",
        "var_controlled": "",
        "precondition": "",
        "steps": [],
        "postcondition": "",
        "tools": "",
        "obs_facts": [],
        "csv_data": [],
        "attachments": [],
        "analysis": "",
        "hyp_eval": "Inconclusive",
        "reasoning": "",
        "caveats": "",
        "conclusion": "",
        "conc_confidence": "Medium",
        "conc_impact": "",
        "next_actions": [],
    }


class ExperimentLogEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Engineering Experiment Log Editor")
        self.root.geometry("1100x740")

        self.current_file = None
        self.metadata = {
            "DocTitle": "Engineering Experiment & Debug Log",
            "DocProject": "",
            "DocSystem": "",
            "DocAuthor": "",
            "DocDate": r"\today",
            "DocVersion": "1.0",
            "DocID": "",
        }
        self.revisions = []
        self.test_cases = []

        self.metadata_vars = {}
        self.status_var = tk.StringVar(value="Status: No file open")

        self.main_ui()

    def main_ui(self):
        self.create_menu()

        root_frame = ttk.Frame(self.root, padding=10)
        root_frame.pack(fill="both", expand=True)

        metadata_frame = ttk.LabelFrame(root_frame, text="DOCUMENT METADATA", padding=10)
        metadata_frame.pack(fill="x", pady=(0, 10))

        labels = [
            "DocTitle",
            "DocProject",
            "DocSystem",
            "DocAuthor",
            "DocDate",
            "DocVersion",
            "DocID",
        ]

        for idx, key in enumerate(labels[:5]):
            ttk.Label(metadata_frame, text=key).grid(row=idx, column=0, sticky="w", padx=(0, 8), pady=3)
            var = tk.StringVar(value=self.metadata[key])
            entry = ttk.Entry(metadata_frame, textvariable=var, width=64)
            entry.grid(row=idx, column=1, sticky="ew", pady=3)
            self.metadata_vars[key] = var

        ttk.Label(metadata_frame, text="DocVersion").grid(row=5, column=0, sticky="w", padx=(0, 8), pady=3)
        ver_var = tk.StringVar(value=self.metadata["DocVersion"])
        ttk.Entry(metadata_frame, textvariable=ver_var, width=18).grid(row=5, column=1, sticky="w", pady=3)
        self.metadata_vars["DocVersion"] = ver_var

        ttk.Label(metadata_frame, text="DocID").grid(row=5, column=1, sticky="e", padx=(0, 320), pady=3)
        docid_var = tk.StringVar(value=self.metadata["DocID"])
        ttk.Entry(metadata_frame, textvariable=docid_var, width=28).grid(row=5, column=1, sticky="e", pady=3)
        self.metadata_vars["DocID"] = docid_var

        metadata_frame.grid_columnconfigure(1, weight=1)

        rev_frame = ttk.LabelFrame(root_frame, text="REVISION HISTORY", padding=10)
        rev_frame.pack(fill="x", pady=(0, 10))

        cols = ("version", "date", "author", "status", "summary")
        self.revision_tree = ttk.Treeview(rev_frame, columns=cols, show="headings", height=4)
        for col in cols:
            self.revision_tree.heading(col, text=col.title())

        self.revision_tree.column("version", width=80, anchor="center")
        self.revision_tree.column("date", width=120, anchor="center")
        self.revision_tree.column("author", width=160, anchor="w")
        self.revision_tree.column("status", width=120, anchor="center")
        self.revision_tree.column("summary", width=520, anchor="w")

        self.revision_tree.grid(row=0, column=0, columnspan=3, sticky="ew")
        ttk.Button(rev_frame, text="Add Row", command=self.add_revision_row).grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Button(rev_frame, text="Delete Row", command=self.delete_revision_row).grid(row=1, column=1, sticky="w", pady=(8, 0))
        rev_frame.grid_columnconfigure(0, weight=1)

        tc_frame = ttk.LabelFrame(root_frame, text="TEST CASES", padding=10)
        tc_frame.pack(fill="both", expand=True)

        self.test_list = tk.Listbox(tc_frame, height=12)
        self.test_list.grid(row=0, column=0, rowspan=2, sticky="nsew")

        btn_col = ttk.Frame(tc_frame)
        btn_col.grid(row=0, column=1, sticky="ns", padx=(10, 0))
        ttk.Button(btn_col, text="Add", width=14, command=lambda: self.open_testcase_editor(None)).pack(pady=4)
        ttk.Button(btn_col, text="Edit", width=14, command=self.edit_selected_test_case).pack(pady=4)
        ttk.Button(btn_col, text="Delete", width=14, command=self.delete_selected_test_case).pack(pady=4)

        tc_frame.grid_columnconfigure(0, weight=1)
        tc_frame.grid_rowconfigure(0, weight=1)

        action_row = ttk.Frame(root_frame)
        action_row.pack(fill="x", pady=(10, 6))
        ttk.Button(action_row, text="Open .tex", command=self.open_file).pack(side="left")
        ttk.Button(action_row, text="Save", command=self.save_file).pack(side="left", padx=6)
        ttk.Button(action_row, text="Save As", command=self.save_as_file).pack(side="left")

        status = ttk.Label(root_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status.pack(fill="x", pady=(6, 0))

    def create_menu(self):
        menubar = tk.Menu(self.root)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open", command=self.open_file)
        file_menu.add_command(label="Save", command=self.save_file)
        file_menu.add_command(label="Save As", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)
        self.root.config(menu=menubar)

    def set_status(self, text):
        self.status_var.set(f"Status: {text}")

    def sync_metadata_from_ui(self):
        for key, var in self.metadata_vars.items():
            self.metadata[key] = var.get().strip()

    def sync_metadata_to_ui(self):
        for key, var in self.metadata_vars.items():
            var.set(self.metadata.get(key, ""))

    def add_revision_row(self):
        version = simpledialog.askstring("Revision", "Version:", parent=self.root)
        if version is None:
            return
        date = simpledialog.askstring("Revision", "Date (YYYY-MM-DD):", parent=self.root) or ""
        author = simpledialog.askstring("Revision", "Author:", parent=self.root) or ""
        status = simpledialog.askstring("Revision", "Status:", parent=self.root) or "Draft"
        summary = simpledialog.askstring("Revision", "Summary of changes:", parent=self.root) or ""
        row = {
            "version": version,
            "date": date,
            "author": author,
            "status": status,
            "summary": summary,
        }
        self.revisions.append(row)
        self.revision_tree.insert("", "end", values=(version, date, author, status, summary))

    def delete_revision_row(self):
        selected = self.revision_tree.selection()
        if not selected:
            return
        index = self.revision_tree.index(selected[0])
        self.revision_tree.delete(selected[0])
        if 0 <= index < len(self.revisions):
            self.revisions.pop(index)

    def refresh_revision_tree(self):
        self.revision_tree.delete(*self.revision_tree.get_children())
        for row in self.revisions:
            self.revision_tree.insert(
                "",
                "end",
                values=(
                    row.get("version", ""),
                    row.get("date", ""),
                    row.get("author", ""),
                    row.get("status", ""),
                    row.get("summary", ""),
                ),
            )

    def refresh_test_list(self):
        self.test_list.delete(0, tk.END)
        for tc in self.test_cases:
            summary = f"{tc.get('test_id', '') or 'TC-???'}  {tc.get('status', 'Draft')}  {tc.get('priority', 'Med')}"
            self.test_list.insert(tk.END, summary)

    def add_field(self, parent, row, label, help_text="", height=3, default=""):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=(3, 0))
        if help_text:
            ttk.Label(parent, text=help_text, foreground="gray").grid(row=row + 1, column=0, sticky="nw", padx=(0, 8))
        text = tk.Text(parent, height=height, width=85)
        text.grid(row=row, column=1, rowspan=2 if help_text else 1, sticky="ew", pady=3)
        if default:
            text.insert("1.0", default)
        return text

    def add_list_section(self, parent, row, label, initial_items):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=(3, 0))
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky="ew")

        listbox = tk.Listbox(frame, height=5)
        listbox.pack(side="left", fill="both", expand=True)
        for item in initial_items:
            listbox.insert(tk.END, item)

        side = ttk.Frame(frame)
        side.pack(side="left", padx=(6, 0), fill="y")

        def add_item():
            value = simpledialog.askstring(label, "Enter item:", parent=parent.winfo_toplevel())
            if value:
                listbox.insert(tk.END, value.strip())

        def remove_item():
            sel = listbox.curselection()
            if sel:
                listbox.delete(sel[0])

        ttk.Button(side, text="Add", width=10, command=add_item).pack(pady=2)
        ttk.Button(side, text="Remove", width=10, command=remove_item).pack(pady=2)

        return listbox

    def add_next_actions_section(self, parent, row, initial_items):
        ttk.Label(parent, text="§9 Next Actions (Action / Owner / Due)").grid(
            row=row,
            column=0,
            sticky="nw",
            padx=(0, 8),
            pady=(3, 0),
        )

        frame = ttk.Frame(parent)
        frame.grid(row=row, column=1, sticky="ew")

        listbox = tk.Listbox(frame, height=5)
        listbox.pack(side="left", fill="both", expand=True)

        for item in initial_items:
            action = item.get("action", "")
            owner = item.get("owner", "")
            due = item.get("due", "")
            listbox.insert(tk.END, f"{action} | {owner} | {due}")

        side = ttk.Frame(frame)
        side.pack(side="left", padx=(6, 0), fill="y")

        def add_item():
            action = simpledialog.askstring("Next Action", "Action:", parent=parent.winfo_toplevel())
            if action is None or not action.strip():
                return
            owner = simpledialog.askstring("Next Action", "Owner:", parent=parent.winfo_toplevel()) or ""
            due = simpledialog.askstring("Next Action", "Due:", parent=parent.winfo_toplevel()) or ""
            listbox.insert(tk.END, f"{action.strip()} | {owner.strip()} | {due.strip()}")

        def remove_item():
            sel = listbox.curselection()
            if sel:
                listbox.delete(sel[0])

        ttk.Button(side, text="Add", width=10, command=add_item).pack(pady=2)
        ttk.Button(side, text="Remove", width=10, command=remove_item).pack(pady=2)

        return listbox

    def open_testcase_editor(self, index=None):
        tc = default_test_case()
        if index is not None and 0 <= index < len(self.test_cases):
            tc.update(self.test_cases[index])

        win = tk.Toplevel(self.root)
        win.title("Test Case Editor")
        win.geometry("980x760")

        canvas = tk.Canvas(win)
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas, padding=10)

        scroll_frame.bind(
            "<Configure>",
            lambda _: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame.grid_columnconfigure(1, weight=1)

        row = 0
        ttk.Label(scroll_frame, text="Identification", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        row += 1

        id_vars = {
            "test_id": tk.StringVar(value=tc["test_id"]),
            "date": tk.StringVar(value=tc["date"]),
            "author": tk.StringVar(value=tc["author"]),
            "status": tk.StringVar(value=tc["status"]),
            "priority": tk.StringVar(value=tc["priority"]),
            "linked_to": tk.StringVar(value=tc["linked_to"]),
        }

        for key, label in [
            ("test_id", "Test ID"),
            ("date", "Date"),
            ("author", "Author"),
            ("status", "Status"),
            ("priority", "Priority"),
            ("linked_to", "Linked To"),
        ]:
            ttk.Label(scroll_frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
            if key in ("status", "priority"):
                values = ["Draft", "In Progress", "Complete"] if key == "status" else ["High", "Med", "Low"]
                cb = ttk.Combobox(scroll_frame, textvariable=id_vars[key], values=values, state="readonly")
                cb.grid(row=row, column=1, sticky="ew", pady=2)
            else:
                ttk.Entry(scroll_frame, textvariable=id_vars[key]).grid(row=row, column=1, sticky="ew", pady=2)
            row += 1

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§1 Problem", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1
        problem_txt = self.add_field(scroll_frame, row, "Problem", "Specific issue being investigated", 4, tc["problem"])
        row += 2

        ttk.Label(scroll_frame, text="§2 Hypothesis", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1
        hyp_if_txt = self.add_field(scroll_frame, row, "If", "Action under test", 2, tc["hyp_if"])
        row += 2
        hyp_then_txt = self.add_field(scroll_frame, row, "Then", "Expected measurable result", 2, tc["hyp_then"])
        row += 2
        hyp_because_txt = self.add_field(scroll_frame, row, "Because", "Reasoning or model", 2, tc["hyp_because"])
        row += 2

        ttk.Label(scroll_frame, text="Confidence").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        hyp_confidence = tk.StringVar(value=tc["hyp_confidence"])
        ttk.Combobox(
            scroll_frame,
            textvariable=hyp_confidence,
            values=["Low", "Medium", "High"],
            state="readonly",
        ).grid(row=row, column=1, sticky="w", pady=2)
        row += 1

        ttk.Label(scroll_frame, text="Based on").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        hyp_based_on = tk.StringVar(value=tc["hyp_based_on"])
        ttk.Entry(scroll_frame, textvariable=hyp_based_on).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§3 Change", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        change_types = {}
        ctype_frame = ttk.Frame(scroll_frame)
        ctype_frame.grid(row=row, column=1, sticky="w")
        ttk.Label(scroll_frame, text="Change Type").grid(row=row, column=0, sticky="w")
        for idx, opt in enumerate(["Experiment", "Debug", "Config", "Code"]):
            var = tk.BooleanVar(value=opt in tc["change_types"])
            change_types[opt] = var
            ttk.Checkbutton(ctype_frame, text=opt, variable=var).grid(row=0, column=idx, padx=4)
        row += 1

        change_desc_txt = self.add_field(scroll_frame, row, "Description", "What changed and why", 3, tc["change_desc"])
        row += 2
        change_diff_txt = self.add_field(scroll_frame, row, "Code Diff", "Exact diff or command (verbatim)", 4, tc["change_diff"])
        row += 2

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§4 Variables", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1
        var_indep_txt = self.add_field(scroll_frame, row, "Independent", "Variables changed", 2, tc["var_independent"])
        row += 2
        var_dep_txt = self.add_field(scroll_frame, row, "Dependent", "Variables measured", 2, tc["var_dependent"])
        row += 2
        var_ctrl_txt = self.add_field(scroll_frame, row, "Controlled", "Variables held constant", 2, tc["var_controlled"])
        row += 2

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§5 Procedure", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        ttk.Label(scroll_frame, text="Pre-condition").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        precondition_var = tk.StringVar(value=tc["precondition"])
        ttk.Entry(scroll_frame, textvariable=precondition_var).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        steps_list = self.add_list_section(scroll_frame, row, "Steps", tc["steps"])
        row += 1

        ttk.Label(scroll_frame, text="Post-condition").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        postcondition_var = tk.StringVar(value=tc["postcondition"])
        ttk.Entry(scroll_frame, textvariable=postcondition_var).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        tools_txt = self.add_field(scroll_frame, row, "Tools", "Instruments / scripts", 2, tc["tools"])
        row += 2

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§6 Results", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        obs_list = self.add_list_section(scroll_frame, row, "Observations (FACT)", tc["obs_facts"])
        row += 1

        csv_data = [row_data[:] for row_data in tc["csv_data"]]

        csv_label = tk.StringVar(value=f"CSV rows: {len(csv_data)}")

        def import_csv():
            file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
            if not file_path:
                return
            try:
                with open(file_path, newline="", encoding="utf-8") as handle:
                    reader = csv.reader(handle)
                    csv_data.clear()
                    csv_data.extend(list(reader))
                csv_label.set(f"CSV rows: {len(csv_data)}")
                self.set_status(f"Imported CSV: {os.path.basename(file_path)}")
            except Exception as exc:
                messagebox.showerror("CSV Import Error", str(exc), parent=win)

        csv_row = ttk.Frame(scroll_frame)
        csv_row.grid(row=row, column=1, sticky="w", pady=2)
        ttk.Button(csv_row, text="Import CSV", command=import_csv).pack(side="left")
        ttk.Label(csv_row, textvariable=csv_label).pack(side="left", padx=8)
        ttk.Label(scroll_frame, text="Quantitative Results").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        row += 1

        attachments_list = tk.Listbox(scroll_frame, height=5)
        ttk.Label(scroll_frame, text="Attachments").grid(row=row, column=0, sticky="nw", padx=(0, 8), pady=2)

        att_frame = ttk.Frame(scroll_frame)
        att_frame.grid(row=row, column=1, sticky="ew")
        attachments_list.pack(in_=att_frame, side="left", fill="both", expand=True)
        for path in tc["attachments"]:
            attachments_list.insert(tk.END, path)

        att_side = ttk.Frame(att_frame)
        att_side.pack(side="left", padx=(6, 0), fill="y")

        def add_files():
            paths = filedialog.askopenfilenames(
                title="Select Attachments",
                filetypes=[("All files", "*.*"), ("Images", "*.png *.jpg *.jpeg")],
            )
            for path in paths:
                attachments_list.insert(tk.END, path)

        def remove_file():
            sel = attachments_list.curselection()
            if sel:
                attachments_list.delete(sel[0])

        ttk.Button(att_side, text="Add Files", width=10, command=add_files).pack(pady=2)
        ttk.Button(att_side, text="Remove", width=10, command=remove_file).pack(pady=2)
        row += 1

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§7 Analysis", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        analysis_txt = self.add_field(scroll_frame, row, "Analysis", "Interpretation of results", 4, tc["analysis"])
        row += 2

        ttk.Label(scroll_frame, text="Hypothesis evaluation").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        hyp_eval_var = tk.StringVar(value=tc["hyp_eval"])
        eval_frame = ttk.Frame(scroll_frame)
        eval_frame.grid(row=row, column=1, sticky="w")
        for idx, opt in enumerate(["Supported", "Refuted", "Inconclusive", "Partially"]):
            ttk.Radiobutton(eval_frame, text=opt, value=opt, variable=hyp_eval_var).grid(row=0, column=idx, padx=4)
        row += 1

        reasoning_txt = self.add_field(scroll_frame, row, "Reasoning", "Why the evaluation holds", 3, tc["reasoning"])
        row += 2
        caveats_txt = self.add_field(scroll_frame, row, "Caveats", "Confounders and caveats", 3, tc["caveats"])
        row += 2

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        ttk.Label(scroll_frame, text="§8 Conclusion", font=("TkDefaultFont", 10, "bold")).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        conclusion_txt = self.add_field(scroll_frame, row, "Conclusion", "Concise finding", 3, tc["conclusion"])
        row += 2

        ttk.Label(scroll_frame, text="Confidence").grid(row=row, column=0, sticky="w", padx=(0, 8), pady=2)
        conc_conf_var = tk.StringVar(value=tc["conc_confidence"])
        ttk.Combobox(
            scroll_frame,
            textvariable=conc_conf_var,
            values=["Low", "Medium", "High"],
            state="readonly",
        ).grid(row=row, column=1, sticky="w", pady=2)
        row += 1

        conc_impact_txt = self.add_field(scroll_frame, row, "Impact", "Impact on system understanding", 2, tc["conc_impact"])
        row += 2

        ttk.Separator(scroll_frame, orient="horizontal").grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        next_actions_list = self.add_next_actions_section(scroll_frame, row, tc["next_actions"])
        row += 1

        def listbox_to_list(listbox):
            return [listbox.get(i) for i in range(listbox.size())]

        def parse_actions(listbox):
            actions = []
            for raw in listbox_to_list(listbox):
                parts = [part.strip() for part in raw.split("|", 2)]
                while len(parts) < 3:
                    parts.append("")
                actions.append({"action": parts[0], "owner": parts[1], "due": parts[2]})
            return actions

        def save_testcase():
            updated = default_test_case()
            updated.update(
                {
                    "test_id": id_vars["test_id"].get().strip(),
                    "date": id_vars["date"].get().strip(),
                    "author": id_vars["author"].get().strip(),
                    "status": id_vars["status"].get().strip(),
                    "priority": id_vars["priority"].get().strip(),
                    "linked_to": id_vars["linked_to"].get().strip(),
                    "problem": problem_txt.get("1.0", "end").strip(),
                    "hyp_if": hyp_if_txt.get("1.0", "end").strip(),
                    "hyp_then": hyp_then_txt.get("1.0", "end").strip(),
                    "hyp_because": hyp_because_txt.get("1.0", "end").strip(),
                    "hyp_confidence": hyp_confidence.get().strip(),
                    "hyp_based_on": hyp_based_on.get().strip(),
                    "change_types": [k for k, var in change_types.items() if var.get()],
                    "change_desc": change_desc_txt.get("1.0", "end").strip(),
                    "change_diff": change_diff_txt.get("1.0", "end").strip(),
                    "var_independent": var_indep_txt.get("1.0", "end").strip(),
                    "var_dependent": var_dep_txt.get("1.0", "end").strip(),
                    "var_controlled": var_ctrl_txt.get("1.0", "end").strip(),
                    "precondition": precondition_var.get().strip(),
                    "steps": listbox_to_list(steps_list),
                    "postcondition": postcondition_var.get().strip(),
                    "tools": tools_txt.get("1.0", "end").strip(),
                    "obs_facts": listbox_to_list(obs_list),
                    "csv_data": [row_data[:] for row_data in csv_data],
                    "attachments": listbox_to_list(attachments_list),
                    "analysis": analysis_txt.get("1.0", "end").strip(),
                    "hyp_eval": hyp_eval_var.get().strip(),
                    "reasoning": reasoning_txt.get("1.0", "end").strip(),
                    "caveats": caveats_txt.get("1.0", "end").strip(),
                    "conclusion": conclusion_txt.get("1.0", "end").strip(),
                    "conc_confidence": conc_conf_var.get().strip(),
                    "conc_impact": conc_impact_txt.get("1.0", "end").strip(),
                    "next_actions": parse_actions(next_actions_list),
                }
            )

            if index is None:
                self.test_cases.append(updated)
            else:
                self.test_cases[index] = updated

            self.refresh_test_list()
            self.set_status(f"Saved test case: {updated.get('test_id') or '(untitled)'}")
            win.destroy()

        ttk.Button(scroll_frame, text="Save Test Case", command=save_testcase).grid(
            row=row,
            column=1,
            sticky="w",
            pady=12,
        )

    def edit_selected_test_case(self):
        sel = self.test_list.curselection()
        if not sel:
            messagebox.showinfo("Edit Test Case", "Select a test case to edit.", parent=self.root)
            return
        self.open_testcase_editor(sel[0])

    def delete_selected_test_case(self):
        sel = self.test_list.curselection()
        if not sel:
            return
        idx = sel[0]
        test_id = self.test_cases[idx].get("test_id", "this item")
        if messagebox.askyesno("Delete Test Case", f"Delete {test_id}?", parent=self.root):
            self.test_cases.pop(idx)
            self.refresh_test_list()
            self.set_status(f"Deleted test case: {test_id}")

    def build_latex(self):
        self.sync_metadata_from_ui()

        meta_block = "\n".join(
            [
                rf"\newcommand{{\DocTitle}}{{{latex_escape(self.metadata.get('DocTitle', ''))}}}",
                rf"\newcommand{{\DocProject}}{{{latex_escape(self.metadata.get('DocProject', ''))}}}",
                rf"\newcommand{{\DocSystem}}{{{latex_escape(self.metadata.get('DocSystem', ''))}}}",
                rf"\newcommand{{\DocAuthor}}{{{latex_escape(self.metadata.get('DocAuthor', ''))}}}",
                rf"\newcommand{{\DocDate}}{{{self.metadata.get('DocDate', '')}}}",
                rf"\newcommand{{\DocVersion}}{{{latex_escape(self.metadata.get('DocVersion', ''))}}}",
                rf"\newcommand{{\DocID}}{{{latex_escape(self.metadata.get('DocID', ''))}}}",
            ]
        )

        revision_rows = []
        if self.revisions:
            for row in self.revisions:
                revision_rows.append(
                    "    "
                    + " & ".join(
                        [
                            latex_escape(row.get("version", "")),
                            latex_escape(row.get("date", "")),
                            latex_escape(row.get("author", "")),
                            latex_escape(row.get("status", "")),
                            latex_escape(row.get("summary", "")),
                        ]
                    )
                    + r" \\" 
                )
        else:
            revision_rows.append(
                "    "
                + " & ".join([
                    latex_escape(self.metadata.get("DocVersion", "1.0")),
                    self.metadata.get("DocDate", r"\today"),
                    latex_escape(self.metadata.get("DocAuthor", "")),
                    "Draft",
                    "Initial document",
                ])
                + r" \\" 
            )

        revision_table = (
            r"\begin{tabularx}{\linewidth}{@{} C{1.5cm} C{2.8cm} L{3.5cm} C{2.2cm} X @{}}"
            + "\n"
            + r"    \toprule"
            + "\n"
            + r"    \textbf{Ver.} & \textbf{Date} & \textbf{Author} & \textbf{Status} & \textbf{Summary of Changes} \\" 
            + "\n"
            + r"    \midrule"
            + "\n"
            + "\n".join(revision_rows)
            + "\n"
            + r"    \bottomrule"
            + "\n"
            + r"\end{tabularx}"
        )

        test_case_blocks = [self._render_test_case(tc) for tc in self.test_cases]

        parts = [
            LATEX_STATIC_PREAMBLE,
            meta_block,
            LATEX_STATIC_POST_METADATA,
            revision_table,
            LATEX_STATIC_SECTIONS_2_TO_4,
            "\n\n".join(test_case_blocks) if test_case_blocks else "% No test cases added yet.",
            LATEX_STATIC_FOOTER,
        ]
        return "\n".join(parts)

    def _checked_box(self, checked):
        return r"\(\boxtimes\)" if checked else r"\(\square\)"

    def _render_csv_table(self, csv_rows):
        if not csv_rows:
            return (
                r"\begin{tabularx}{\linewidth}{@{} C{1.3cm} C{1.8cm} C{3cm} C{3cm} X @{}}"
                + "\n"
                + r"    \toprule"
                + "\n"
                + r"    \textbf{Run} & \textbf{Input} & \textbf{Response A} & \textbf{Response B} & \textbf{Notes} \\" 
                + "\n"
                + r"    \midrule"
                + "\n"
                + r"    1 & & & & \\" 
                + "\n"
                + r"    \bottomrule"
                + "\n"
                + r"\end{tabularx}"
            )

        col_count = max(1, len(csv_rows[0]))
        col_def = "@{} " + " ".join(["X" for _ in range(col_count)]) + " @{}"
        lines = [rf"\begin{{tabularx}}{{\linewidth}}{{{col_def}}}", r"    \toprule"]
        for idx, row in enumerate(csv_rows):
            escaped = [latex_escape(cell) for cell in row]
            lines.append("    " + " & ".join(escaped) + r" \\" )
            if idx == 0:
                lines.append(r"    \midrule")
        lines.append(r"    \bottomrule")
        lines.append(r"\end{tabularx}")
        return "\n".join(lines)

    def _render_test_case(self, tc):
        change_types = set(tc.get("change_types", []))

        priority = tc.get("priority", "Med")
        p_high = self._checked_box(priority == "High")
        p_med = self._checked_box(priority == "Med")
        p_low = self._checked_box(priority == "Low")

        eval_value = tc.get("hyp_eval", "Inconclusive")
        eval_supported = self._checked_box(eval_value == "Supported")
        eval_refuted = self._checked_box(eval_value == "Refuted")
        eval_inconclusive = self._checked_box(eval_value == "Inconclusive")
        eval_partially = self._checked_box(eval_value == "Partially")

        conc = tc.get("conc_confidence", "Medium")
        conc_low = self._checked_box(conc == "Low")
        conc_med = self._checked_box(conc == "Medium")
        conc_high = self._checked_box(conc == "High")

        hyp_conf = tc.get("hyp_confidence", "Low")
        hyp_low = self._checked_box(hyp_conf == "Low")
        hyp_med = self._checked_box(hyp_conf == "Medium")
        hyp_high = self._checked_box(hyp_conf == "High")

        steps = tc.get("steps", [])
        step_lines = "\n".join([f"    \\item {latex_escape(item)}" for item in steps]) or "    \\item N/A"

        obs = tc.get("obs_facts", [])
        obs_lines = "\n".join([f"    \\item \\fact{{{latex_escape(item)}}}" for item in obs]) or "    \\item \\fact{N/A}"

        attachments = tc.get("attachments", [])
        att_lines = []
        for path in attachments:
            norm = path.replace("\\", "/")
            att_lines.append(f"    \\item \\texttt{{{latex_escape(norm)}}}")
            ext = os.path.splitext(norm.lower())[1]
            if ext in (".png", ".jpg", ".jpeg"):
                att_lines.append(f"    \\item[] \\includegraphics[width=0.85\\linewidth]{{{latex_escape(norm)}}}")
        if not att_lines:
            att_lines.append("    \\item \\texttt{attachments/TC-XXX/} --- N/A")

        next_actions = tc.get("next_actions", [])
        next_action_rows = []
        if next_actions:
            for idx, action in enumerate(next_actions, start=1):
                next_action_rows.append(
                    "    "
                    + " & ".join(
                        [
                            str(idx),
                            latex_escape(action.get("action", "")),
                            latex_escape(action.get("owner", "")),
                            latex_escape(action.get("due", "")),
                        ]
                    )
                    + r" \\" 
                )
        else:
            next_action_rows.append(r"    1 & [Action] & [Owner] & [Due] \\")

        analysis_lines = [line.strip() for line in tc.get("analysis", "").splitlines() if line.strip()]
        if not analysis_lines:
            analysis_lines = ["N/A"]
        analysis_block = "\n\n".join([f"\\interp{{{latex_escape(line)}}}" for line in analysis_lines])

        return rf"""
% ============================================================
\begin{{testcase}}
% ============================================================

\subsection*{{Identification}}
\begin{{tabularx}}{{\linewidth}}{{@{{}} L{{3cm}} X L{{3cm}} X @{{}}}}
    \textbf{{Test ID:}}  & \texttt{{{latex_escape(tc.get('test_id', ''))}}}    & \textbf{{Date:}}      & {latex_escape(tc.get('date', '')) or r'\today'} \\
    \textbf{{Author:}}   & {latex_escape(tc.get('author', ''))}             & \textbf{{Status:}}    & {latex_escape(tc.get('status', 'Draft'))}  \\
    \textbf{{Priority:}} & {p_high}\,High\enspace{p_med}\,Med\enspace{p_low}\,Low
                       & \textbf{{Linked to:}} & {latex_escape(tc.get('linked_to', ''))}  \\
\end{{tabularx}}

\bigskip
\subsection*{{1.\enspace Problem / Issue Being Addressed}}
{latex_escape(tc.get('problem', 'N/A')) or 'N/A'}

\bigskip
\subsection*{{2.\enspace Hypothesis}}
\begin{{metabox}}
\textit{{If}} {latex_escape(tc.get('hyp_if', 'N/A'))},\\[4pt]
\textit{{then}} {latex_escape(tc.get('hyp_then', 'N/A'))},\\[4pt]
\textit{{because}} {latex_escape(tc.get('hyp_because', 'N/A'))}.
\end{{metabox}}

\medskip
\textbf{{Confidence:}}\enspace
{hyp_low}\,Low\enspace
{hyp_med}\,Medium\enspace
{hyp_high}\,High
\qquad
\textbf{{Based on:}}\enspace {latex_escape(tc.get('hyp_based_on', ''))}

\bigskip
\subsection*{{3.\enspace Test / Change Description}}
\textbf{{Type:}}\enspace
{self._checked_box('Experiment' in change_types)}\,Experiment\enspace
{self._checked_box('Debug' in change_types)}\,Debug action\enspace
{self._checked_box('Config' in change_types)}\,Configuration change\enspace
{self._checked_box('Code' in change_types)}\,Code change

\medskip
\textbf{{Description:}}\\
{latex_escape(tc.get('change_desc', 'N/A')) or 'N/A'}

\medskip
\textbf{{Exact change (diff / config delta / command):}}
\begin{{verbatim}}
{tc.get('change_diff', 'N/A') or 'N/A'}
\end{{verbatim}}

\bigskip
\subsection*{{4.\enspace Variables}}
\begin{{tabularx}}{{\linewidth}}{{@{{}} L{{3cm}} X X @{{}}}}
    \toprule
    \textbf{{Category}}  & \textbf{{Variable Name}}             & \textbf{{Value / Range / Unit}}    \\
    \midrule
    Independent        & {latex_escape(tc.get('var_independent', 'N/A')) or 'N/A'}      & [value] \\
    \midrule
    Dependent          & {latex_escape(tc.get('var_dependent', 'N/A')) or 'N/A'}        & [value] \\
    \midrule
    Controlled         & {latex_escape(tc.get('var_controlled', 'N/A')) or 'N/A'}       & [value] \\
    \bottomrule
\end{{tabularx}}

\bigskip
\subsection*{{5.\enspace Test Procedure}}
\textbf{{Pre-condition:}}\\
{latex_escape(tc.get('precondition', 'N/A')) or 'N/A'}

\begin{{enumerate}}[leftmargin=2em, label=\arabic*., itemsep=3pt]
{step_lines}
\end{{enumerate}}

\textbf{{Post-condition / cleanup:}}\\
{latex_escape(tc.get('postcondition', 'N/A')) or 'N/A'}

\medskip
\textbf{{Tools \& instruments:}}
\begin{{itemize}}[leftmargin=1.8em, itemsep=2pt]
    \item {latex_escape(tc.get('tools', 'N/A')) or 'N/A'}
\end{{itemize}}

\bigskip
\subsection*{{6.\enspace Results}}
\subsubsection*{{6a.\ Quantitative Data}}
{self._render_csv_table(tc.get('csv_data', []))}

\medskip
\subsubsection*{{6b.\ Qualitative Observations}}
\begin{{itemize}}[leftmargin=1.8em, itemsep=4pt]
{obs_lines}
\end{{itemize}}

\medskip
\subsubsection*{{6c.\ Attachments \& References}}
\begin{{itemize}}[leftmargin=1.8em, itemsep=2pt]
{"\n".join(att_lines)}
\end{{itemize}}

\bigskip
\subsection*{{7.\enspace Analysis}}
{analysis_block}

\medskip
\textbf{{Hypothesis evaluation:}}\\
{eval_supported}\,Supported\enspace
{eval_refuted}\,Refuted\enspace
{eval_inconclusive}\,Inconclusive\enspace
{eval_partially}\,Partially supported

\medskip
\textbf{{Reasoning:}}\\
{latex_escape(tc.get('reasoning', 'N/A')) or 'N/A'}

\medskip
\textbf{{Confounders \& caveats:}}
\begin{{itemize}}[leftmargin=1.8em, itemsep=2pt]
    \item {latex_escape(tc.get('caveats', 'N/A')) or 'N/A'}
\end{{itemize}}

\bigskip
\subsection*{{8.\enspace Conclusion}}
\textbf{{Finding:}}\\
{latex_escape(tc.get('conclusion', 'N/A')) or 'N/A'}

\medskip
\textbf{{Confidence in finding:}}\enspace
{conc_low}\,Low\enspace
{conc_med}\,Medium\enspace
{conc_high}\,High

\medskip
\textbf{{Impact on system understanding:}}\\
{latex_escape(tc.get('conc_impact', 'N/A')) or 'N/A'}

\bigskip
\subsection*{{9.\enspace Next Actions}}
\begin{{tabularx}}{{\linewidth}}{{@{{}} C{{0.5cm}} X L{{2.8cm}} L{{2.8cm}} @{{}}}}
    \toprule
    \textbf{{\#}} & \textbf{{Action}} & \textbf{{Owner}} & \textbf{{Due / Status}} \\
    \midrule
{"\n".join(next_action_rows)}
    \bottomrule
\end{{tabularx}}

% ============================================================
\end{{testcase}}
% ============================================================
""".strip()

    def parse_latex(self, path):
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()

        for key in ["DocTitle", "DocProject", "DocSystem", "DocAuthor", "DocDate", "DocVersion", "DocID"]:
            pattern = re.compile(r"\\newcommand\{\\" + re.escape(key) + r"\}\{(.*?)\}", re.DOTALL)
            match = pattern.search(text)
            if match:
                self.metadata[key] = match.group(1).strip()

        rev_section = re.search(
            r"\\section\{Revision History\}.*?\\begin\{tabularx\}.*?\\midrule(.*?)\\bottomrule",
            text,
            re.DOTALL,
        )
        self.revisions = []
        if rev_section:
            for line in rev_section.group(1).splitlines():
                line = line.strip()
                if not line or line.startswith("%"):
                    continue
                line = re.sub(r"\\\\\s*$", "", line).strip()
                parts = [part.strip() for part in line.split("&")]
                if len(parts) >= 5:
                    self.revisions.append(
                        {
                            "version": parts[0],
                            "date": parts[1],
                            "author": parts[2],
                            "status": parts[3],
                            "summary": " & ".join(parts[4:]),
                        }
                    )

        blocks = re.findall(r"\\begin\{testcase\}(.*?)\\end\{testcase\}", text, re.DOTALL)
        parsed_cases = []

        for block in blocks:
            tc = default_test_case()

            id_match = re.search(
                r"\\textbf\{Test ID:\}\s*&\s*\\texttt\{(.*?)\}\s*&\s*\\textbf\{Date:\}\s*&\s*(.*?)\\\\",
                block,
                re.DOTALL,
            )
            if id_match:
                tc["test_id"] = id_match.group(1).strip()
                tc["date"] = id_match.group(2).strip()

            author_match = re.search(
                r"\\textbf\{Author:\}\s*&\s*(.*?)\s*&\s*\\textbf\{Status:\}\s*&\s*(.*?)\\\\",
                block,
                re.DOTALL,
            )
            if author_match:
                tc["author"] = author_match.group(1).strip()
                tc["status"] = author_match.group(2).strip()

            priority_line = re.search(r"\\textbf\{Priority:\}(.*?)\\textbf\{Linked to:\}\s*&\s*(.*?)\\\\", block, re.DOTALL)
            if priority_line:
                tc["linked_to"] = priority_line.group(2).strip()
                p_text = priority_line.group(1)
                if "boxtimes" in p_text and "High" in p_text.split("boxtimes")[-1][:20]:
                    tc["priority"] = "High"
                elif "boxtimes" in p_text and "Low" in p_text.split("boxtimes")[-1][:20]:
                    tc["priority"] = "Low"
                else:
                    tc["priority"] = "Med"

            sec_problem = re.search(
                r"\\subsection\*\{1\\.\\enspace Problem / Issue Being Addressed\}(.*?)\\subsection\*\{2\\.\\enspace Hypothesis\}",
                block,
                re.DOTALL,
            )
            if sec_problem:
                tc["problem"] = sec_problem.group(1).strip()

            hyp_if = re.search(r"\\textit\{If\}\s*(.*?),\\\\\[4pt\]", block, re.DOTALL)
            hyp_then = re.search(r"\\textit\{then\}\s*(.*?),\\\\\[4pt\]", block, re.DOTALL)
            hyp_because = re.search(r"\\textit\{because\}\s*(.*?)\.", block, re.DOTALL)
            if hyp_if:
                tc["hyp_if"] = hyp_if.group(1).strip()
            if hyp_then:
                tc["hyp_then"] = hyp_then.group(1).strip()
            if hyp_because:
                tc["hyp_because"] = hyp_because.group(1).strip()

            conf_line = re.search(
                r"\\textbf\{Confidence:\}\\enspace(.*?)\\qquad\\s*\\textbf\{Based on:\}\\enspace\s*(.*?)\n",
                block,
                re.DOTALL,
            )
            if conf_line:
                c_text = conf_line.group(1)
                tc["hyp_based_on"] = conf_line.group(2).strip()
                if "boxtimes" in c_text and "High" in c_text.split("boxtimes")[-1][:20]:
                    tc["hyp_confidence"] = "High"
                elif "boxtimes" in c_text and "Medium" in c_text.split("boxtimes")[-1][:20]:
                    tc["hyp_confidence"] = "Medium"
                else:
                    tc["hyp_confidence"] = "Low"

            sec_change = re.search(
                r"\\subsection\*\{3\\.\\enspace Test / Change Description\}(.*?)\\subsection\*\{4\\.\\enspace Variables\}",
                block,
                re.DOTALL,
            )
            if sec_change:
                chunk = sec_change.group(1)
                for ctype in ["Experiment", "Debug action", "Configuration change", "Code change"]:
                    marker = r"boxtimes"
                    c_match = re.search(marker + r"\\,\s*" + re.escape(ctype), chunk)
                    if c_match:
                        if ctype.startswith("Debug"):
                            tc["change_types"].append("Debug")
                        elif ctype.startswith("Configuration"):
                            tc["change_types"].append("Config")
                        elif ctype.startswith("Code"):
                            tc["change_types"].append("Code")
                        else:
                            tc["change_types"].append("Experiment")

                desc_match = re.search(r"\\textbf\{Description:\}\\\\(.*?)\\textbf\{Exact change", chunk, re.DOTALL)
                if desc_match:
                    tc["change_desc"] = desc_match.group(1).strip()
                diff_match = re.search(r"\\begin\{verbatim\}(.*?)\\end\{verbatim\}", chunk, re.DOTALL)
                if diff_match:
                    tc["change_diff"] = diff_match.group(1).strip()

            sec_var = re.search(
                r"\\subsection\*\{4\\.\\enspace Variables\}(.*?)\\subsection\*\{5\\.\\enspace Test Procedure\}",
                block,
                re.DOTALL,
            )
            if sec_var:
                rows = re.findall(r"\n\s*(Independent|Dependent|Controlled)\s*&\s*(.*?)\s*&", sec_var.group(1))
                for kind, value in rows:
                    if kind == "Independent":
                        tc["var_independent"] = value.strip()
                    elif kind == "Dependent":
                        tc["var_dependent"] = value.strip()
                    else:
                        tc["var_controlled"] = value.strip()

            pre_match = re.search(r"\\textbf\{Pre-condition:\}\\\\\s*(.*?)\n\n\\begin\{enumerate\}", block, re.DOTALL)
            if pre_match:
                tc["precondition"] = pre_match.group(1).strip()

            tc["steps"] = [item.strip() for item in re.findall(r"\\item\s+(.*?)\n", block)]

            post_match = re.search(r"\\textbf\{Post-condition / cleanup:\}\\\\\s*(.*?)\n\n\\medskip", block, re.DOTALL)
            if post_match:
                tc["postcondition"] = post_match.group(1).strip()

            tools_match = re.search(r"\\textbf\{Tools \\& instruments:\}(.*?)\\bigskip", block, re.DOTALL)
            if tools_match:
                tc["tools"] = "\n".join(re.findall(r"\\item\s+(.*?)\n", tools_match.group(1))).strip()

            tc["obs_facts"] = [m.strip() for m in re.findall(r"\\item\s+\\fact\{(.*?)\}", block, re.DOTALL)]

            csv_match = re.search(r"\\subsubsection\*\{6a\\.\\ Quantitative Data\}(.*?)\\subsubsection\*\{6b", block, re.DOTALL)
            if csv_match:
                rows = re.findall(r"\n\s*(.*?)\\\\", csv_match.group(1))
                parsed_rows = []
                for row_text in rows:
                    row_text = row_text.strip()
                    if not row_text or row_text.startswith("\\"):
                        continue
                    if "&" in row_text:
                        parsed_rows.append([cell.strip() for cell in row_text.split("&")])
                tc["csv_data"] = parsed_rows

            tc["attachments"] = [m.strip() for m in re.findall(r"\\texttt\{(.*?)\}", block)]

            analysis_match = re.search(r"\\subsection\*\{7\\.\\enspace Analysis\}(.*?)\\textbf\{Hypothesis evaluation:\}", block, re.DOTALL)
            if analysis_match:
                interps = re.findall(r"\\interp\{(.*?)\}", analysis_match.group(1), re.DOTALL)
                tc["analysis"] = "\n\n".join([i.strip() for i in interps if i.strip()])
                if not tc["analysis"]:
                    tc["analysis"] = analysis_match.group(1).strip()

            eval_line = re.search(r"\\textbf\{Hypothesis evaluation:\}\\\\(.*?)\\medskip", block, re.DOTALL)
            if eval_line:
                e_text = eval_line.group(1)
                if "boxtimes" in e_text and "Supported" in e_text.split("boxtimes")[-1][:24]:
                    tc["hyp_eval"] = "Supported"
                elif "boxtimes" in e_text and "Refuted" in e_text.split("boxtimes")[-1][:24]:
                    tc["hyp_eval"] = "Refuted"
                elif "boxtimes" in e_text and "Partially" in e_text.split("boxtimes")[-1][:24]:
                    tc["hyp_eval"] = "Partially"
                else:
                    tc["hyp_eval"] = "Inconclusive"

            reason_match = re.search(r"\\textbf\{Reasoning:\}\\\\\s*(.*?)\\medskip", block, re.DOTALL)
            if reason_match:
                tc["reasoning"] = reason_match.group(1).strip()

            caveat_match = re.search(r"\\textbf\{Confounders \\& caveats:\}(.*?)\\bigskip", block, re.DOTALL)
            if caveat_match:
                caveats = re.findall(r"\\item\s+(.*?)\n", caveat_match.group(1))
                tc["caveats"] = "\n".join([c.strip() for c in caveats]).strip()

            finding_match = re.search(r"\\textbf\{Finding:\}\\\\\s*(.*?)\\medskip", block, re.DOTALL)
            if finding_match:
                tc["conclusion"] = finding_match.group(1).strip()

            conc_conf_match = re.search(r"\\textbf\{Confidence in finding:\}\\enspace(.*?)\\medskip", block, re.DOTALL)
            if conc_conf_match:
                c_text = conc_conf_match.group(1)
                if "boxtimes" in c_text and "High" in c_text.split("boxtimes")[-1][:20]:
                    tc["conc_confidence"] = "High"
                elif "boxtimes" in c_text and "Low" in c_text.split("boxtimes")[-1][:20]:
                    tc["conc_confidence"] = "Low"
                else:
                    tc["conc_confidence"] = "Medium"

            impact_match = re.search(r"\\textbf\{Impact on system understanding:\}\\\\\s*(.*?)\\bigskip", block, re.DOTALL)
            if impact_match:
                tc["conc_impact"] = impact_match.group(1).strip()

            next_match = re.search(r"\\subsection\*\{9\\.\\enspace Next Actions\}(.*?)\\end\{tabularx\}", block, re.DOTALL)
            if next_match:
                action_rows = re.findall(r"\n\s*(\d+)\s*&\s*(.*?)\s*&\s*(.*?)\s*&\s*(.*?)\\\\", next_match.group(1), re.DOTALL)
                tc["next_actions"] = [
                    {"action": a.strip(), "owner": o.strip(), "due": d.strip()}
                    for _, a, o, d in action_rows
                ]

            parsed_cases.append(tc)

        self.test_cases = parsed_cases
        self.sync_metadata_to_ui()
        self.refresh_revision_tree()
        self.refresh_test_list()

    def open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("LaTeX Files", "*.tex"), ("All files", "*.*")],
            title="Open LaTeX Log",
        )
        if not path:
            return
        try:
            self.parse_latex(path)
            self.current_file = path
            self.set_status(f"Opened {os.path.basename(path)}")
        except Exception as exc:
            messagebox.showerror("Open Error", str(exc), parent=self.root)
            self.set_status("Failed to open file")

    def save_file(self):
        if not self.current_file:
            self.save_as_file()
            return
        self._write_to_path(self.current_file)

    def save_as_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".tex",
            filetypes=[("LaTeX Files", "*.tex"), ("All files", "*.*")],
            title="Save LaTeX Log As",
        )
        if not path:
            return
        self.current_file = path
        self._write_to_path(path)

    def _write_to_path(self, path):
        try:
            content = self.build_latex()
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            self.set_status(f"Saved {os.path.basename(path)}")
            messagebox.showinfo("Saved", f"Saved: {path}", parent=self.root)
        except Exception as exc:
            messagebox.showerror("Save Error", str(exc), parent=self.root)
            self.set_status("Failed to save file")


if __name__ == "__main__":
    root = tk.Tk()
    app = ExperimentLogEditor(root)
    root.mainloop()
