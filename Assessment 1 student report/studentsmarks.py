import os
import tkinter as tk
from tkinter import messagebox

APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_FOLDER, "resources", "studentMarks.txt")

# The rules for the marks
NUM_COURSEWORK_MARKS = 3
MAX_COURSEWORK_MARK = 20
MAX_EXAM_MARK = 100
MAX_TOTAL = NUM_COURSEWORK_MARKS * MAX_COURSEWORK_MARK + MAX_EXAM_MARK   
MIN_CODE = 1000
MAX_CODE = 9999

# Grade boundaries: a student gets the first grade whose minimum
# percentage they reach. Anything below the last minimum is an F.
# Change these numbers here if your grading scheme is different.
GRADE_BOUNDARIES = [
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (50, "D"),
]

# colour scheme
BLACK = "#000000"
WHITE = "#FFFFFF"
GREY = "#555555"
LIGHT_GREY = "#EEEEEE"
DARK_GREY = "#444444"

FONT = "Helvetica"
TABLE_FONT = "Courier"


def makeFont(size, style=""):
    """A font tuple that is always italic (e.g. makeFont(11, "bold") = bold italic)."""
    return (FONT, size, (style + " italic").strip())


DEFAULT_STUDENT_DATA = """
1345,John Curry,8,15,7,45
2345,Sam Sturtivant,14,15,14,77
9876,Lee Scott,17,11,16,99
3724,Matt Thompson,19,11,15,81
1212,Ron Herrema,14,17,18,66
8439,Jake Hobbs,10,11,10,43
2344,Jo Hyde,6,15,10,55
9384,Gareth Southgate,5,6,8,33
8327,Alan Shearer,20,20,20,100
2983,Les Ferdinand,15,17,18,92
"""

def parseStudentLine(line):
    """Turn one line of text into a student dictionary.

    The line looks like:  1345,John Curry,8,15,7,45
    Returns None if the line is not valid.
    """
    parts = [part.strip() for part in line.split(",")]

    if len(parts) != 2 + NUM_COURSEWORK_MARKS + 1:
        return None

    try:
        return {
            "code": int(parts[0]),
            "name": parts[1],
            "marks": [int(parts[2]), int(parts[3]), int(parts[4])],
            "exam": int(parts[5]),
        }
    except ValueError:
        return None


def readStudentsFromText(text):
    """Read many lines of text. Returns (list of students, lines skipped)."""
    studentList = []
    skipped = 0

    for line in text.splitlines():
        line = line.strip()

        # ignore blank lines
        if line == "":
            continue

        # a line with no comma is the "number of students" line
        if "," not in line:
            continue

        student = parseStudentLine(line)
        if student is None:
            skipped += 1
        else:
            studentList.append(student)

    return studentList, skipped


def loadStudents():
    """Load the students from the file, or from the built-in list.

    Returns (students, where they came from, lines skipped).
    """
    if os.path.isfile(DATA_FILE):
        with open(DATA_FILE) as file:
            text = file.read()
        source = "studentMarks.txt"
    else:
        text = DEFAULT_STUDENT_DATA
        source = "built-in list"

    studentList, skipped = readStudentsFromText(text)
    return studentList, source, skipped


def saveStudents():
    """Write every student to the file. Returns True if it worked."""
    try:
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        with open(DATA_FILE, "w") as file:
            # how many students there are
            file.write(str(len(students)) + "\n")
            for s in students:
                m = s["marks"]
                file.write(f"{s['code']},{s['name']},{m[0]},{m[1]},{m[2]},{s['exam']}\n")
    except OSError as error:
        messagebox.showerror("Could not save", f"The file could not be saved:\n{error}")
        return False
    return True

def getCourseworkTotal(s):
    """Add up the three coursework marks (out of 60)."""
    return sum(s["marks"])


def getTotal(s):
    """Coursework total plus exam mark (out of 160)."""
    return getCourseworkTotal(s) + s["exam"]


def getPercentage(s):
    """The overall percentage for one student."""
    return getTotal(s) / MAX_TOTAL * 100


def getGrade(percentage):
    """Turn a percentage into a grade letter."""
    for minimum, letter in GRADE_BOUNDARIES:
        if percentage >= minimum:
            return letter
    return "F"


def getAveragePercentage(studentList):
    """The average percentage of a list of students (0 if the list is empty)."""
    if len(studentList) == 0:
        return 0.0
    return sum(getPercentage(s) for s in studentList) / len(studentList)


def findByCode(code):
    """Return the student with this code, or None."""
    for s in students:
        if s["code"] == code:
            return s
    return None


def searchStudents(text):
    """Find students whose number matches exactly, or whose name contains the text."""
    text = text.strip().lower()
    if text == "":
        return []
    return [s for s in students
            if text == str(s["code"]) or text in s["name"].lower()]


def toNumber(text, low, high):
    """Return the number if text is a whole number from low to high, else None."""
    try:
        number = int(text)
    except ValueError:
        return None
    if low <= number <= high:
        return number
    return None


def buildStudent(nameText, codeText, markTexts, examText):
    """Check the values typed into the Add form.

    Returns (student, "") if everything is fine, or (None, error message).
    """
    # names
    name = nameText.strip()
    if name == "":
        return None, "Please enter the student's name."
    if "," in name:
        return None, "The name can't contain a comma."

    # student number
    code = toNumber(codeText, MIN_CODE, MAX_CODE)
    if code is None:
        return None, f"Student number must be a whole number from {MIN_CODE} to {MAX_CODE}."
    if findByCode(code) is not None:
        return None, f"Student number {code} is already used."

    # coursework marks
    marks = []
    for number, text in enumerate(markTexts, start=1):
        mark = toNumber(text, 0, MAX_COURSEWORK_MARK)
        if mark is None:
            return None, (f"Coursework mark {number} must be a whole number "
                          f"from 0 to {MAX_COURSEWORK_MARK}.")
        marks.append(mark)

    # exam mark
    exam = toNumber(examText, 0, MAX_EXAM_MARK)
    if exam is None:
        return None, f"Exam mark must be a whole number from 0 to {MAX_EXAM_MARK}."

    return {"code": code, "name": name, "marks": marks, "exam": exam}, ""


def makeTable(studentList):
    """Turn a list of students into a text table.

    The table is 49 characters wide so it fits in the small window.
    "Course" is the coursework total (out of 60).
    """
    text = f"{'Name':<17}{'Number':<7}{'Course':<7}{'Exam':<5}{'Overall':<8}Grade\n"
    text += "-" * 49 + "\n"

    for s in studentList:
        percent = getPercentage(s)
        overall = f"{percent:.1f}%"
        text += (f"{s['name'][:16]:<17}{s['code']:<7}{getCourseworkTotal(s):<7}"
                 f"{s['exam']:<5}{overall:<8}{getGrade(percent)}\n")

    return text


def makeSummary(studentList):
    """The two summary lines shown under the full table."""
    text = f"Students in class: {len(studentList)}\n"
    text += f"Average percentage: {getAveragePercentage(studentList):.1f}%"
    return text


def show(text):
    """Put text in the big output box."""
    output.config(state="normal")
    output.delete("1.0", "end")
    output.insert("end", text)
    output.config(state="disabled")


def setStatus(message):
    """Put a message in the grey bar at the bottom of the window."""
    statusBar.config(text=message)


def makeButton(parent, text, command):
    """A black button with white text."""
    return tk.Button(parent, text=text, command=command, bg=BLACK, fg=WHITE,
                     activebackground=DARK_GREY, activeforeground=WHITE,
                     font=makeFont(10, "bold"), relief="flat", padx=10, pady=2,
                     cursor="hand2")


def makeLabel(parent, text, **options):
    """A plain black-on-white label."""
    return tk.Label(parent, text=text, bg=WHITE, fg=BLACK, font=makeFont(10), **options)


def makeEntry(parent, width=16):
    """A white typing box with a thin black border."""
    return tk.Entry(parent, width=width, bg=WHITE, fg=BLACK, font=makeFont(10),
                    relief="solid", bd=1, insertbackground=BLACK)


def setup(index, title, hint=""):
    """Start a new screen.

    Sets the title and the hint line, clears the input area and the output
    box, and highlights the menu button that was pressed.
    """
    header.config(text=title)
    hintLabel.config(text=hint)

    for widget in inputArea.winfo_children():
        widget.destroy()
    show("")

    for number, button in enumerate(menuButtons):
        if number == index:
            button.config(bg=WHITE, fg=BLACK)
        else:
            button.config(bg=BLACK, fg=WHITE)

    setStatus("")

def viewAll():
    """Menu 1: show every student, then the count and the class average."""
    setup(0, "All students", "Course = coursework total (out of 60).")

    if len(students) == 0:
        show("There are no students.")
        return

    show(makeTable(students) + "\n" + makeSummary(students))


def findStudent():
    """Menu 2: search for a student by name or number.

    The results update every time a key is pressed, so there is no
    separate Find button.
    """
    setup(1, "Find a student", "Results appear as you type.")

    makeLabel(inputArea, "Name or number:").pack(side="left")
    box = makeEntry(inputArea, width=20)
    box.pack(side="left", padx=8)
    box.focus_set()

    def search(event=None):
        text = box.get()
        if text.strip() == "":
            show("Type a name or student number above.")
            setStatus("")
            return

        found = searchStudents(text)
        if len(found) == 0:
            show("No student found.")
            setStatus("No matches.")
        else:
            show(makeTable(found))
            setStatus(f"{len(found)} student(s) found.")

    box.bind("<KeyRelease>", search)
    search()


def addStudent():
    """Menu 3: a form for adding a new student. Saved to the file straight away."""
    setup(2, "Add a student", "Fill in all six boxes.")

    labels = [
        "Name",
        f"Student no. ({MIN_CODE}-{MAX_CODE})",
        f"Coursework 1 (0-{MAX_COURSEWORK_MARK})",
        f"Coursework 2 (0-{MAX_COURSEWORK_MARK})",
        f"Coursework 3 (0-{MAX_COURSEWORK_MARK})",
        f"Exam mark (0-{MAX_EXAM_MARK})",
    ]

    # one label and one typing box for each piece of information
    boxes = []
    for row, label in enumerate(labels):
        makeLabel(inputArea, label, anchor="w", width=24).grid(row=row, column=0, pady=1)
        box = makeEntry(inputArea)
        box.grid(row=row, column=1, pady=1)
        box.bind("<Return>", lambda event: add())
        boxes.append(box)
    boxes[0].focus_set()

    def add():
        # check everything the user typed
        student, error = buildStudent(boxes[0].get(), boxes[1].get(),
                                      [boxes[2].get(), boxes[3].get(), boxes[4].get()],
                                      boxes[5].get())
        if error != "":
            messagebox.showerror("Check the boxes", error)
            return

        # add the student and save the file 
        students.append(student)
        if not saveStudents():
            students.remove(student)
            return

        # clear the form ready for the next student
        for box in boxes:
            box.delete(0, "end")
        boxes[0].focus_set()

        show("Student added:\n" + makeTable([student]))
        setStatus(f"There are now {len(students)} students.")

    makeButton(inputArea, "Add student", add).grid(row=6, column=1, sticky="w", pady=4)


def removeStudent():
    """Menu 4: remove a student. Type a name or number, then press Remove.

    The matching students are listed as you type. A student is only removed
    when exactly one student matches, and you are asked to confirm first.
    The file is updated straight away.
    """
    setup(3, "Remove a student", "Type a name or number, then press Remove.")

    makeLabel(inputArea, "Name or number:").pack(side="left")
    box = makeEntry(inputArea, width=20)
    box.pack(side="left", padx=8)
    box.focus_set()

    def search(event=None):
        text = box.get()
        if text.strip() == "":
            show("Type a name or student number above.")
            return

        found = searchStudents(text)
        if len(found) == 0:
            show("No student found.")
        else:
            show(makeTable(found))

    def remove():
        found = searchStudents(box.get())

        # make sure it is clear which student is meant
        if len(found) == 0:
            messagebox.showerror("Remove student",
                                 "No student found. Type a name or student number first.")
            return
        if len(found) > 1:
            messagebox.showerror("Remove student",
                                 f"{len(found)} students match. Type more of the name, "
                                 "or the student number, so only one is left.")
            return

        # ask before deleting anything
        student = found[0]
        if not messagebox.askyesno("Remove student",
                                   f"Remove {student['name']} ({student['code']})?\n"
                                   "They will also be removed from the file."):
            return

        # remove the student and save the file (put them back if saving fails)
        position = students.index(student)
        students.remove(student)
        if not saveStudents():
            students.insert(position, student)
            return

        box.delete(0, "end")
        show(f"Removed:\n{student['name']} ({student['code']})")
        setStatus(f"There are now {len(students)} students.")

    makeButton(inputArea, "Remove", remove).pack(side="left")
    box.bind("<KeyRelease>", search)
    search()


root = tk.Tk()
root.title("Student Manager")
root.geometry("500x500")
root.resizable(False, False)
root.configure(bg=WHITE)

# Load the students now that the window exists, so message boxes can open
students, dataSource, skippedLines = loadStudents()

if dataSource == "built-in list":
    saveStudents()

# the menu
menu = tk.Frame(root, bg=BLACK)
menu.pack(side="top", fill="x")

MENU_ITEMS = [
    ("1. View all", viewAll),
    ("2. Find", findStudent),
    ("3. Add student", addStudent),
    ("4. Remove", removeStudent),
]

menuButtons = []
for text, command in MENU_ITEMS:
    button = tk.Button(menu, text=text, command=command, bg=BLACK, fg=WHITE,
                       activebackground=DARK_GREY, activeforeground=WHITE,
                       relief="flat", font=makeFont(10, "bold"), padx=8, pady=4,
                       cursor="hand2")
    button.pack(side="left", padx=(6, 0), pady=6)
    menuButtons.append(button)

tk.Button(menu, text="Quit", command=root.destroy, bg="#2A2A2A", fg=WHITE,
          activebackground=DARK_GREY, activeforeground=WHITE, relief="flat",
          font=makeFont(10, "bold"), padx=8, pady=4, cursor="hand2"
          ).pack(side="right", padx=6, pady=6)

# status bar
statusBar = tk.Label(root, text="", anchor="w", font=makeFont(9), bg=LIGHT_GREY,
                     fg=GREY, padx=10, pady=3)
statusBar.pack(side="bottom", fill="x")

# title, hint, input area and output 
header = tk.Label(root, text="", font=makeFont(14, "bold"), bg=WHITE, fg=BLACK)
header.pack(anchor="w", padx=10, pady=(6, 0))

hintLabel = tk.Label(root, text="", font=makeFont(9), bg=WHITE, fg=GREY)
hintLabel.pack(anchor="w", padx=10)

inputArea = tk.Frame(root, bg=WHITE)
inputArea.pack(anchor="w", padx=10, pady=4)

output = tk.Text(root, font=(TABLE_FONT, 9, "italic"), bg=WHITE, fg=BLACK,
                 relief="solid", bd=1, state="disabled", wrap="none", height=8,
                 padx=4, pady=2)
output.pack(fill="both", expand=True, padx=10, pady=(0, 6))

# start
viewAll()

message = f"{len(students)} students loaded from {dataSource}"
if skippedLines > 0:
    message += f"  ({skippedLines} invalid line(s) skipped)"
setStatus(message)

root.mainloop()