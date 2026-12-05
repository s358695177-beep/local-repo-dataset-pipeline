"""Windows desktop interface for source-backed local repository questions."""

import ctypes
import queue
import subprocess
import sys
import tkinter as tk
from functools import partial
from pathlib import Path
from threading import Thread
from tkinter import filedialog, ttk
from tkinter.scrolledtext import ScrolledText

from .desktop_i18n import LANGUAGE_NAMES, translate
from .desktop_models import ask_with_adapter, inspect_setup, prepare_adapter
from .desktop_workspace import (
    Workspace, WorkspaceError, answer_language, display_path, example_question, find_answer, generate_bank,
    last_workspace, preferences, question_bank, settings_path, write_json,
)


PAGE = "#f5f6f9"
WHITE = "#ffffff"
INK = "#202337"
MUTED = "#56596e"
ACCENT = "#a52236"
MISS = "Answer not found in the local question bank."


def answer_text(record, labels):
    output = record["output"]
    question = f"{labels('Matched question')}\n{record['input']}"
    if record["task_type"] == "business_qa":
        return f"{question}\n\n{labels('Answer')}\n{output['answer']}"
    sections = [question, output["summary"]]
    for title, key in (("Current behavior", "current_facts"), ("Proposed changes", "proposed_changes")):
        sections.append(labels(title) + "\n" + "\n".join(f"- {item['statement']}" for item in output[key]))
    sections.append(labels("Constraints") + "\n" + "\n".join(f"- {value}" for value in output["constraints"]))
    checks = [f"{i}. {item['scenario']}\n   {labels('Expected')}: {item['expected']}"
              for i, item in enumerate(output["acceptance_checks"], 1)]
    sections.append(labels("Acceptance checks") + "\n" + "\n".join(checks))
    return "\n\n".join(sections)


def evidence_text(record):
    return "\n\n".join(f"{item['file_path']}:{item['start_line']}-{item['end_line']}\n{item['code']}"
                       for item in record["evidence"])


def show_text(widget, value):
    widget.configure(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", value)
    widget.configure(state="disabled")


class DesktopApp:
    def __init__(self, root, settings=None):
        self.root = root
        self.settings = settings if settings is not None else settings_path()
        language = preferences(self.settings).get("language")
        self.language = language if isinstance(language, str) and language in LANGUAGE_NAMES else "en"
        self.workspace = None
        self.project = None
        self.last_result = None
        self.generated_result = False
        self.example = None
        self.draft = False
        self.setting_question = False
        self.events = queue.Queue()
        self.busy = False
        self.screen = ""
        self.notice = tk.StringVar(root)
        self.notice_message = ("", {})
        self.root.title(self.t("Local Repository Q&A"))
        self.root.geometry("1120x760")
        self.root.minsize(890, 590)
        self.root.option_add("*Font", ("Segoe UI", 10))
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background=PAGE)
        self.style.configure("TLabel", background=PAGE, foreground=INK, font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"))
        self.style.configure("Heading.TLabel", font=("Segoe UI", 13, "bold"))
        self.style.configure("Muted.TLabel", foreground=MUTED)
        self.style.configure("TButton", font=("Segoe UI", 10), padding=(12, 7))
        self.style.configure("Primary.TButton", background=ACCENT, foreground=WHITE, borderwidth=0,
                             font=("Segoe UI", 10, "bold"), padding=(16, 8))
        self.style.map("Primary.TButton", background=[("disabled", "#b58a92"), ("active", "#c23046")],
                       foreground=[("disabled", WHITE)])
        self.style.configure("Welcome.TButton", background=WHITE, foreground=ACCENT, borderwidth=0,
                             font=("Segoe UI", 12, "bold"), padding=(28, 13))
        self.style.map("Welcome.TButton", background=[("active", "#ffe8ed")])
        self.style.configure("Treeview", rowheight=35, font=("Segoe UI", 10), fieldbackground=WHITE,
                             background=WHITE, foreground=INK)
        self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), padding=(5, 7))
        self.style.map("Treeview", background=[("selected", "#f3dce2")], foreground=[("selected", INK)])
        self.style.configure("TNotebook", background=PAGE, borderwidth=0)
        self.style.configure("TNotebook.Tab", padding=(12, 7), font=("Segoe UI", 10))
        self.style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor="#eee0e3")
        self.style.configure("WelcomeLanguage.TFrame", background="#710f26")
        self.style.configure("WelcomeLanguage.TLabel", background="#710f26", foreground=WHITE)
        self.event_poll = self.root.after(40, self.process_events)
        self.root.bind("<Destroy>", self.cancel_event_poll, add="+")
        self.show_welcome()

    @property
    def font(self):
        return {"en": "Segoe UI", "zh-CN": "Microsoft YaHei UI", "hi": "Nirmala UI"}[self.language]

    def t(self, message, **values):
        return translate(self.language, message, **values)

    def set_notice(self, message, **values):
        self.notice_message = (message, values)
        self.notice.set(self.t(message, **values) if message else "")

    def remember(self):
        data = preferences(self.settings) | {"language": self.language}
        if self.workspace:
            data["workspace"] = str(self.workspace.directory)
        write_json(self.settings, data)

    def language_picker(self, parent, welcome=False):
        panel = ttk.Frame(parent, padding=(6, 4), style="WelcomeLanguage.TFrame" if welcome else "TFrame")
        if welcome:
            panel.place(relx=1, x=-18, y=14, anchor="ne")
        else:
            panel.pack(anchor="e", pady=(4, 4))
        ttk.Label(panel, text=self.t("Language"),
                  style="WelcomeLanguage.TLabel" if welcome else "TLabel").pack(side="left", padx=(0, 7))
        self.language_choice = ttk.Combobox(panel, state="readonly", width=13, font=(self.font, 10),
                                            values=tuple(LANGUAGE_NAMES.values()))
        self.language_choice.set(LANGUAGE_NAMES[self.language])
        self.language_choice.pack(side="left")
        self.language_choice.bind("<<ComboboxSelected>>", self.change_language)

    def change_language(self, _event=None):
        selection = self.language_choice.get()
        language = next(key for key, label in LANGUAGE_NAMES.items() if label == selection)
        if language == self.language:
            return
        current_notice = self.notice_message
        self.language = language
        self.root.title(self.t("Local Repository Q&A"))
        try:
            self.remember()
        except OSError as error:
            self.show_error(error)
        if self.screen == "welcome":
            self.show_welcome()
        elif self.screen == "workspace":
            self.show_workspace_picker()
        else:
            self.question_edited()
            question, search, url = self.question.get("1.0", "end-1c"), self.search.get(), self.url.get()
            example, draft = self.example, self.draft
            selected_tab = self.tabs.index("current")
            self.show_repository_screen(search)
            self.refresh_projects()
            self.set_question(question, example, draft=draft)
            if example:
                self.show_example(example)
            self.url.set(url)
            self.render_result()
            self.tabs.select(selected_tab)
            if self.busy:
                self.progressbar.start(14)
        message, values = current_notice if self.busy else self.notice_message
        self.set_notice(message, **values)

    def screen_frame(self, screen):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.screen = screen
        for style, size, weight in (("TLabel", 10, "normal"), ("Title.TLabel", 22, "bold"),
                                    ("Heading.TLabel", 13, "bold"), ("TButton", 10, "normal"),
                                    ("Primary.TButton", 10, "bold"), ("Welcome.TButton", 12, "bold"),
                                    ("Treeview", 10, "normal"), ("Treeview.Heading", 10, "bold"),
                                    ("TNotebook.Tab", 10, "normal")):
            self.style.configure(style, font=(self.font, size, weight))
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True)
        return frame

    def show_welcome(self):
        frame = self.screen_frame("welcome")
        canvas = tk.Canvas(frame, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        title = canvas.create_text(0, 0, text=self.t("Welcome to Local Repository Q&A"),
                                   font=(self.font, 28, "bold"), fill=WHITE)
        button = ttk.Button(canvas, text=self.t("Get started"), command=self.get_started, style="Welcome.TButton")
        start = canvas.create_window(0, 0, window=button)

        def layout(event):
            canvas.delete("gradient")
            top, bottom = (104, 15, 36), (206, 48, 65)
            for y in range(0, event.height, 3):
                color = "#" + "".join(f"{round(a + (b-a) * y / event.height):02x}" for a, b in zip(top, bottom))
                canvas.create_rectangle(0, y, event.width, y + 3, fill=color, outline="", tags="gradient")
            canvas.tag_lower("gradient")
            canvas.coords(title, event.width / 2, event.height * 0.44)
            canvas.coords(start, event.width / 2, event.height * 0.56)

        canvas.bind("<Configure>", layout)
        self.language_picker(frame, welcome=True)

    def get_started(self):
        saved = last_workspace(self.settings)
        if saved:
            try:
                self.open_workspace(saved)
                return
            except (OSError, ValueError, KeyError, TypeError):
                self.set_notice("The last workspace could not be opened. Choose a workspace to continue.")
        self.show_workspace_picker()

    def show_workspace_picker(self):
        frame = self.screen_frame("workspace")
        self.language_picker(frame)
        card = ttk.Frame(frame, padding=32)
        card.place(relx=0.5, rely=0.46, anchor="center")
        ttk.Label(card, text=self.t("Choose a workspace"), style="Title.TLabel").pack(pady=(0, 10))
        ttk.Label(card, text=self.t("Create a DatasetPipeline folder or open an existing workspace."),
                  style="Muted.TLabel").pack(pady=(0, 20))
        actions = ttk.Frame(card)
        actions.pack()
        ttk.Button(actions, text=self.t("Create workspace"), style="Primary.TButton",
                   command=partial(self.pick_workspace, True)).pack(side="left", padx=5)
        ttk.Button(actions, text=self.t("Open workspace"), command=partial(self.pick_workspace, False)).pack(
            side="left", padx=5)
        ttk.Label(card, textvariable=self.notice, style="Muted.TLabel", wraplength=575).pack(pady=(18, 0))

    def pick_workspace(self, create):
        title = "Select a parent folder" if create else "Open a Dataset Pipeline workspace"
        directory = self.choose_folder(title)
        if not directory:
            return
        try:
            workspace = Workspace.create(Path(directory)) if create else Workspace.open(Path(directory))
            self.open_workspace(workspace.directory)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.show_error(error)

    def open_workspace(self, path):
        workspace = Workspace.open(path)
        projects = workspace.projects()
        self.workspace = workspace
        self.remember()
        self.project = None
        self.last_result = None
        self.generated_result = False
        self.example = None
        self.draft = False
        self.show_repository_screen()
        self.refresh_projects(projects=projects)
        self.set_notice("Select a repository to ask a question." if projects else "Add a repository to get started.")

    def show_repository_screen(self, filter_text=""):
        frame = self.screen_frame("repositories")
        frame.configure(padding=(24, 6, 24, 14))
        self.language_picker(frame)
        header = ttk.Frame(frame)
        header.pack(fill="x", pady=(0, 15))
        ttk.Label(header, text=self.t("Repositories"), style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(header, text=str(self.workspace.directory), style="Muted.TLabel", wraplength=700).grid(
            row=1, column=0, sticky="w")
        header.columnconfigure(0, weight=1)
        change = ttk.Button(header, text=self.t("Change workspace"), command=self.show_workspace_picker)
        change.grid(row=0, column=1, rowspan=2)

        add = ttk.Frame(frame)
        add.pack(fill="x", pady=(0, 17))
        add.columnconfigure(2, weight=1)
        local = ttk.Button(add, text=self.t("+ Add local folder"), command=self.pick_local)
        local.grid(row=0, column=0, padx=(0, 14))
        ttk.Label(add, text=self.t("GitHub repository URL")).grid(row=0, column=1, padx=(0, 7))
        self.url = tk.StringVar(self.root)
        url = ttk.Entry(add, textvariable=self.url, font=(self.font, 10))
        url.grid(row=0, column=2, sticky="ew", padx=(0, 7), ipady=4)
        github = ttk.Button(add, text=self.t("Add from GitHub"), command=self.add_from_github)
        github.grid(row=0, column=3)

        footer = ttk.Frame(frame)
        footer.pack(side="bottom", fill="x", pady=(13, 0))
        self.progressbar = ttk.Progressbar(footer, mode="indeterminate", length=110)
        self.progressbar.pack(side="right", padx=(12, 0))
        ttk.Label(footer, textvariable=self.notice, style="Muted.TLabel", wraplength=870).pack(side="left")

        panels = ttk.Panedwindow(frame, orient="horizontal")
        panels.pack(fill="both", expand=True)
        side = ttk.Frame(panels, padding=(0, 0, 14, 0), width=385)
        ask = ttk.Frame(panels, padding=(17, 0, 0, 0), width=625)
        panels.add(side, weight=2)
        panels.add(ask, weight=3)
        ttk.Label(side, text=self.t("Search repositories"), style="Heading.TLabel").pack(anchor="w")
        self.search = tk.StringVar(self.root, value=filter_text)
        search = ttk.Entry(side, textvariable=self.search, font=(self.font, 10))
        search.pack(fill="x", pady=(6, 10), ipady=4)
        self.search.trace_add("write", lambda *_: self.refresh_projects())
        tree_frame = ttk.Frame(side)
        tree_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tree_frame, columns=("commit", "bank"), selectmode="browse", show="tree headings")
        self.tree.heading("#0", text=self.t("Repository"))
        self.tree.heading("commit", text=self.t("Commit"))
        self.tree.heading("bank", text=self.t("Question bank"))
        self.tree.column("#0", width=150, minwidth=80)
        self.tree.column("commit", width=102, minwidth=80)
        self.tree.column("bank", width=115, minwidth=90)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select_repository)
        self.details = tk.StringVar(self.root)
        ttk.Label(side, textvariable=self.details, style="Muted.TLabel").pack(anchor="w", pady=(8, 3))
        self.source_location, self.bank_location = tk.StringVar(self.root), tk.StringVar(self.root)
        for label, value in (("Source", self.source_location), ("Question bank", self.bank_location)):
            location = ttk.Frame(side)
            location.pack(fill="x", pady=(0, 4))
            ttk.Label(location, text=self.t(label), style="Muted.TLabel").pack(side="left", padx=(0, 6))
            ttk.Entry(location, state="readonly", textvariable=value, font=(self.font, 9)).pack(
                side="left", fill="x", expand=True)
        project_actions = ttk.Frame(side)
        project_actions.pack(fill="x")
        self.generate_button = ttk.Button(project_actions, text=self.t("Generate question bank"),
                                          command=self.start_generation)
        self.generate_button.pack(side="left")
        self.model_button = ttk.Button(project_actions, text=self.t("Model settings"), command=self.open_model_settings)
        self.model_button.pack(side="left", padx=(6, 0))

        ttk.Label(ask, text=self.t("Ask a question"), style="Title.TLabel").pack(anchor="w")
        self.selected_name = tk.StringVar(self.root, value=self.t("Select a repository"))
        ttk.Label(ask, textvariable=self.selected_name, style="Muted.TLabel").pack(anchor="w", pady=(0, 12))
        question_header = ttk.Frame(ask)
        question_header.pack(fill="x")
        self.question_kind = tk.StringVar(self.root, value=self.t("Question"))
        ttk.Label(question_header, textvariable=self.question_kind, style="Heading.TLabel").pack(side="left")
        self.example_button = ttk.Button(question_header, text=self.t("Use an example"), command=self.use_example)
        self.example_button.pack(side="right")
        self.question = tk.Text(ask, height=4, wrap="word", padx=9, pady=8, borderwidth=1, relief="solid",
                                font=(self.font, 11), background=WHITE, foreground=INK, insertbackground=INK)
        self.question.pack(fill="x", pady=(6, 8))
        self.question.bind("<<Modified>>", self.question_edited)
        self.ask_button = ttk.Button(ask, text=self.t("Ask"), style="Primary.TButton", command=self.ask_question)
        self.ask_button.pack(anchor="e", pady=(0, 10))
        self.tabs = ttk.Notebook(ask)
        self.tabs.pack(fill="both", expand=True)
        self.answer = ScrolledText(self.tabs, wrap="word", padx=12, pady=10, relief="flat", state="disabled",
                                   font=(self.font, 11), background=WHITE, foreground=INK)
        self.evidence = ScrolledText(self.tabs, wrap="word", padx=12, pady=10, relief="flat", state="disabled",
                                     font=("Consolas", 10), background=WHITE, foreground=INK)
        self.tabs.add(self.answer, text=self.t("Answer"))
        self.tabs.add(self.evidence, text=self.t("Source evidence"))
        self.controls = (change, local, url, github, search)
        self.update_controls()

    def refresh_projects(self, selected=None, projects=None):
        projects = self.workspace.projects() if projects is None else projects
        selected = selected or self.project
        self.projects_by_path = {str(project.directory): project for project in projects}
        self.banks = {project.directory: question_bank(project) for project in projects}
        query = self.search.get().strip().casefold()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for project in projects:
            if query in f"{project.name} {project.repository} {project.repo} {project.commit}".casefold():
                state = self.t("Ready" if self.banks[project.directory] else "Not generated")
                self.tree.insert("", "end", iid=str(project.directory), text=project.name,
                                 values=(project.commit[:12], state))
        if selected and self.tree.exists(str(selected.directory)):
            item = str(selected.directory)
            self.tree.selection_set(item)
            self.tree.see(item)
            self.present_project(selected)
        else:
            self.present_project(None)

    def select_repository(self, _event):
        selection = self.tree.selection()
        if not selection:
            return
        if not self.busy:
            self.present_project(self.projects_by_path[selection[0]])
        elif self.project and selection[0] != str(self.project.directory):
            self.tree.selection_set(str(self.project.directory))

    def present_project(self, project):
        changed = project != self.project
        if changed:
            self.question_edited()
            if self.example:
                self.set_question("")
            self.last_result = None
            self.generated_result = False
            show_text(self.answer, "")
            show_text(self.evidence, "")
        self.project = project
        self.selected_name.set(self.t("{name} · Local question bank", name=project.name) if project else
                               self.t("Select a repository"))
        if project:
            bank = self.banks[project.directory] or project.output_root
            self.details.set(f"{self.t('Commit')}: {project.commit}")
            self.source_location.set(str(project.repo))
            self.bank_location.set(display_path(bank))
            if self.banks[project.directory] and not self.draft and self.example is None:
                self.use_example()
        else:
            self.details.set("")
            self.source_location.set("")
            self.bank_location.set("")
        self.update_controls()

    def update_controls(self):
        if self.screen != "repositories":
            return
        flag = ("disabled",) if self.busy else ("!disabled",)
        for control in self.controls:
            control.state(flag)
        available = self.project and self.banks.get(self.project.directory)
        self.ask_button.state(("!disabled",) if available and not self.busy else ("disabled",))
        self.example_button.state(("!disabled",) if available and not self.busy else ("disabled",))
        self.model_button.state(("!disabled",) if available and not self.busy else ("disabled",))
        self.generate_button.state(("!disabled",) if self.project and not available and not self.busy else ("disabled",))

    def pick_local(self):
        folder = self.choose_folder("Select a local Git repository")
        if folder:
            self.add_local(Path(folder))

    def choose_folder(self, title):
        if sys.platform == "win32":
            locale = {"en": "en-US", "zh-CN": "zh-CN", "hi": "hi-IN"}[self.language]
            languages = ctypes.create_unicode_buffer(locale + "\0")
            ctypes.windll.kernel32.SetThreadPreferredUILanguages(8, languages, ctypes.byref(ctypes.c_ulong()))
        return filedialog.askdirectory(title=self.t(title), parent=self.root, mustexist=True)

    def add_local(self, folder):
        self.run_job(lambda _: self.workspace.add_local(folder), self.repository_added, "Reading the local Git repository...")

    def add_from_github(self):
        value = self.url.get()
        self.run_job(lambda progress: self.workspace.add_github(value, progress), self.repository_added,
                     "Checking the GitHub repository URL...")

    def repository_added(self, result):
        project, created = result
        if self.search.get():
            self.search.set("")
        self.refresh_projects(selected=project)
        if created and not self.banks[project.directory]:
            self.set_notice("Question bank will be saved to {path}", path=project.output_root)
            self.root.after_idle(self.start_generation)
        else:
            self.set_notice("This repository is already in the workspace.")

    def start_generation(self):
        project = self.project
        if project is None:
            return
        self.run_job(lambda progress: generate_bank(project, progress), partial(self.bank_generated, project),
                     "Preparing {path}...", path=project.output_root)

    def bank_generated(self, project, bank):
        self.refresh_projects(selected=project)
        self.set_notice("Question bank ready at {path}", path=display_path(bank))
        self.open_model_settings(first=True)

    def open_model_settings(self, first=False):
        project = self.project
        self.run_job(lambda progress: inspect_setup(self.workspace, project, progress),
                     partial(self.show_model_settings, first=first), "Checking model and adapter compatibility...")

    def show_model_settings(self, plan, question=None, first=False):
        if plan.ready:
            message = "A matching Astra adapter is ready for this project."
            action = "Use existing adapter"
        elif plan.needs_download:
            message = "Download the shared base model and fine-tune Astra on this project's verified training split."
            action = "Download and fine-tune"
        else:
            message = "The base model is already available. Fine-tune an Astra adapter for this project's verified training split."
            action = "Download and fine-tune" if first else "Fine-tune"
        text = self.t(message) + "\n\n" + self.t("Shared model: {path}", path=display_path(plan.model))
        skip = "Back to question" if question else "Skip for now"
        choices = ((action, lambda: self.start_model(plan, question, consent=not plan.ready)),
                   (skip, lambda: self.skip_model(question)))
        self.dialog(text, choices=choices, title="Model settings", dismiss=choices[1][1])

    def skip_model(self, question):
        self.set_notice(MISS if question else "Model setup skipped. The local question bank is ready.")

    def start_model(self, plan, question, *, consent):
        language = self.language

        def action(progress):
            adapter = prepare_adapter(plan, progress, consent=consent)
            if question is None:
                return adapter
            return ask_with_adapter(plan, adapter, question, language, progress, trained=consent)[0]

        def complete(result):
            if question is None:
                self.set_notice("Astra adapter ready at {path}", path=display_path(result))
            else:
                self.show_answer(result, generated=True)

        self.run_job(action, complete, "Preparing Astra...")

    def set_question(self, text, example=None, *, draft=False):
        self.setting_question = True
        try:
            self.question.delete("1.0", "end")
            self.question.insert("1.0", text)
            self.question.edit_modified(False)
        finally:
            self.setting_question = False
        self.example, self.draft = example, draft
        self.update_question_kind()

    def update_question_kind(self):
        label = "Question draft" if self.draft else "Example question" if self.example else "Question"
        self.question_kind.set(self.t(label))

    def question_edited(self, _event=None):
        if not self.setting_question and self.question.edit_modified():
            self.example, self.draft = None, True
            self.question.edit_modified(False)
            self.update_question_kind()

    def use_example(self):
        if self.project is None:
            return
        try:
            record = example_question(self.project)
            if record is not None:
                self.show_example(record)
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.show_error(error)

    def show_example(self, record):
        localized = answer_language(self.project, record, self.language)
        self.set_question(localized["input"] if localized else record["input"], record)
        if localized is None:
            self.set_notice("This example has no {language} version in the local question bank.",
                            language=LANGUAGE_NAMES[self.language])

    def ask_question(self):
        project = self.project
        if project is None:
            return
        question = self.question.get("1.0", "end-1c").strip()
        if not question:
            self.set_notice("Enter a question before selecting Ask.")
            self.question.focus_set()
            return
        def lookup(progress):
            row = find_answer(project, question)
            return (row, None) if row else (None, inspect_setup(self.workspace, project, progress))

        def complete(result):
            row, plan = result
            if row:
                self.show_answer(row)
            elif plan.ready:
                self.start_model(plan, question, consent=False)
            else:
                self.show_answer(None)
                self.show_model_settings(plan, question)

        self.run_job(lookup, complete, "Checking the local question bank...")

    def show_answer(self, row, *, generated=False):
        self.tabs.select(self.answer)
        self.last_result = row if row is not None else False
        self.generated_result = generated
        self.render_result()

    def render_result(self):
        if self.last_result is None:
            return
        if self.last_result is False:
            show_text(self.answer, self.t(MISS))
            show_text(self.evidence, "")
            self.set_notice(MISS)
            return
        try:
            row = (self.last_result if self.generated_result else
                   answer_language(self.project, self.last_result, self.language))
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.show_error(error)
            return
        show_text(self.evidence, evidence_text(self.last_result))
        if row is None:
            message = "This question has no {language} version in the local question bank."
            values = {"language": LANGUAGE_NAMES[self.language]}
            show_text(self.answer, self.t(message, **values))
            self.set_notice(message, **values)
            return
        show_text(self.answer, answer_text(row, self.t))
        if self.generated_result:
            self.set_notice("Astra answer with Git-verified evidence · {record}", record=row["record_id"])
        else:
            self.set_notice("Verified against Git · {record}", record=row["record_id"])

    def run_job(self, action, on_success, message, **values):
        if self.busy:
            return
        self.busy = True
        self.set_notice(message, **values)
        self.update_controls()
        self.progressbar.start(14)

        def work():
            try:
                result = action(lambda text, **details: self.events.put(("progress", (text, details))))
                self.events.put(("done", (on_success, result)))
            except Exception as error:
                self.events.put(("error", error))

        Thread(target=work, daemon=True).start()

    def process_events(self):
        self.event_poll = None
        while not self.events.empty():
            event, payload = self.events.get_nowait()
            if event == "progress":
                message, values = payload
                self.set_notice(message, **values)
                continue
            self.busy = False
            self.progressbar.stop()
            self.progressbar.configure(value=0)
            self.update_controls()
            if event == "error":
                self.show_error(payload)
            else:
                callback, result = payload
                callback(result)
        self.event_poll = self.root.after(40, self.process_events)

    def cancel_event_poll(self, event):
        if event.widget is self.root and self.event_poll is not None:
            self.root.after_cancel(self.event_poll)
            self.event_poll = None

    def show_error(self, error):
        if isinstance(error, WorkspaceError):
            message, values = error.message, error.values
        elif isinstance(error, FileNotFoundError):
            message, values = "A required file, folder, or program could not be found.", {}
        elif isinstance(error, PermissionError):
            message, values = "Access was denied. Check permission for this path.", {}
        elif isinstance(error, subprocess.TimeoutExpired):
            message, values = "The Git operation timed out. Check the repository path or network and try again.", {}
        else:
            message, values = "The operation could not be completed ({kind}).", {"kind": type(error).__name__}
        self.set_notice(message, **values)
        text = self.t(message, **values)
        if isinstance(error, OSError) and error.filename:
            text += "\n" + str(error.filename)
        self.dialog(text)

    def dialog(self, text, *, choices=(), title="Local Repository Q&A", dismiss=None):
        dialog = tk.Toplevel(self.root)
        dialog.title(self.t(title))
        dialog.transient(self.root)
        dialog.resizable(False, False)
        panel = ttk.Frame(dialog, padding=22)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=text, justify="left", wraplength=470).pack(anchor="w")
        actions = ttk.Frame(panel)
        actions.pack(anchor="e", pady=(16, 0))

        def close(callback):
            dialog.destroy()
            if callback:
                callback()

        for index, (label, callback) in enumerate(choices or (("OK", None),)):
            button = ttk.Button(actions, text=self.t(label), command=partial(close, callback),
                                style="Primary.TButton" if index == 0 else "TButton")
            button.pack(side="left", padx=4)
        dialog.grab_set()
        button.focus_set()
        dialog.bind("<Escape>", lambda _: close(dismiss))
        dialog.protocol("WM_DELETE_WINDOW", partial(close, dismiss))

    def close(self):
        if self.busy:
            self.dialog(self.t("Wait for the current operation to finish before closing."))
            return
        self.root.destroy()


def main():
    root = tk.Tk()
    DesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
