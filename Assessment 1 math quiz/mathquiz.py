import random
import re
import tkinter as tk

# settings
QUESTIONS_PER_GAME = 10
POINTS_FIRST_TRY = 10
POINTS_SECOND_TRY = 5

# difficulty levels
LEVELS = {
    1: ("Easy", 1, 9),
    2: ("Moderate", 100, 999),
    3: ("Advanced", 1000, 9999),
}

FONT = "Helvetica"
BG = "#F4F6FB"
CARD = "#FFFFFF"
TEXT = "#1F2937"
GREY = "#6B7280"
PRIMARY = "#4F6BED"
GREEN = "#2EAD6B"
RED = "#E5484D"
ORANGE = "#F59E0B"
KEY_BG = "#E3E8F5"
LEVEL_COLOURS = {1: GREEN, 2: PRIMARY, 3: RED}


# functions
def randomInt(level):
    """Return a random number whose size is set by the difficulty level."""
    _, low, high = LEVELS[level]
    return random.randint(low, high)


def decideOperation():
    """Randomly choose '+' or '-' and return it as a character."""
    return random.choice(["+", "-"])


def getRank(score):
    """Turn a score out of 100 into a (grade, comment) pair."""
    if score > 90:
        return "A+", "Outstanding!"
    if score >= 80:
        return "A", "Excellent work!"
    if score >= 70:
        return "B", "Well done!"
    if score >= 60:
        return "C", "Good effort!"
    if score >= 50:
        return "D", "Keep practising!"
    return "F", "Don't give up - try again!"


# phone sized portrait window
class MathsQuiz(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Maths Quiz")
        self.geometry("380x700")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.screen = tk.Frame(self, bg=BG)
        self.screen.pack(fill="both", expand=True)

        # only allow an optional leading "-" followed by up to 5 digits
        self.validateCmd = (self.register(self.validateEntry), "%P")

        self.displayMenu()

    # utilities
    @staticmethod
    def validateEntry(proposed):
        return re.fullmatch(r"-?\d{0,5}", proposed) is not None

    def clearScreen(self):
        self.unbind("<Return>")             # Enter only works during the quiz
        for widget in self.screen.winfo_children():
            widget.destroy()

    def makeButton(self, parent, text, command, bg=PRIMARY, fg="white",
                   size=16, pady=12):
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=bg, activeforeground=fg,
                         font=(FONT, size, "bold"), relief="flat", bd=0,
                         pady=pady, cursor="hand2")

    def showFeedback(self, message, colour):
        self.feedbackLabel.config(text=message, fg=colour)

    # the menu
    def displayMenu(self):
        """Show the difficulty level menu."""
        self.clearScreen()
        tk.Label(self.screen, text="Maths Quiz", font=(FONT, 30, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(90, 0))
        tk.Label(self.screen, text="DIFFICULTY LEVEL",
                 font=(FONT, 12, "bold"), bg=BG, fg=GREY).pack(pady=(36, 10))

        for level, (name, _, _) in LEVELS.items():
            self.makeButton(self.screen, f"{level}. {name}",
                            lambda l=level: self.startQuiz(l),
                            bg=LEVEL_COLOURS[level], size=15, pady=14
                            ).pack(fill="x", padx=28, pady=8)

        tk.Label(self.screen,
                 text=f"{QUESTIONS_PER_GAME} questions  •  "
                      f"{POINTS_FIRST_TRY} pts first try, "
                      f"{POINTS_SECOND_TRY} pts second try",
                 font=(FONT, 10), bg=BG, fg=GREY).pack(side="bottom", pady=24)

    # quiz screen
    def startQuiz(self, level):
        self.level = level
        self.score = 0
        self.questionNum = 0
        self.correctCount = 0
        self.streak = 0
        self.bestStreak = 0
        self.answered = False
        self.buildQuizScreen()
        self.nextQuestion()

    def buildQuizScreen(self):
        self.clearScreen()
        self.bind("<Return>", lambda event: self.submitAnswer())

        header = tk.Frame(self.screen, bg=BG)
        header.pack(fill="x", padx=20, pady=(18, 4))
        self.qLabel = tk.Label(header, font=(FONT, 12, "bold"), bg=BG, fg=GREY)
        self.qLabel.pack(side="left")
        self.scoreLabel = tk.Label(header, font=(FONT, 14, "bold"), bg=BG,
                                   fg=PRIMARY)
        self.scoreLabel.pack(side="right")

        self.streakLabel = tk.Label(self.screen, font=(FONT, 13, "bold"), bg=BG)
        self.streakLabel.pack(pady=(2, 6))

        # everything below sits in the middle of the window
        center = tk.Frame(self.screen, bg=BG)
        center.pack(expand=True, fill="x")

        card = tk.Frame(center, bg=CARD)
        card.pack(fill="x", padx=20)
        self.problemLabel = tk.Label(card, font=(FONT, 32, "bold"), bg=CARD,
                                     fg=TEXT)
        self.problemLabel.pack(pady=(20, 8))
        self.entry = tk.Entry(card, font=(FONT, 26, "bold"), justify="center",
                              width=8, relief="flat", bg=KEY_BG, fg=TEXT,
                              disabledbackground=KEY_BG, disabledforeground=TEXT,
                              highlightthickness=2, highlightbackground=KEY_BG,
                              highlightcolor=PRIMARY, validate="key",
                              validatecommand=self.validateCmd)
        self.entry.pack(pady=(0, 20), ipady=6)

        self.feedbackLabel = tk.Label(center, font=(FONT, 13, "bold"),
                                      bg=BG, height=2)
        self.feedbackLabel.pack(pady=(10, 0))

        self.submitBtn = self.makeButton(center, "Submit", self.submitAnswer,
                                         bg=PRIMARY, size=17, pady=10)
        self.submitBtn.pack(fill="x", padx=24, pady=(6, 0))

    def nextQuestion(self):
        if self.questionNum >= QUESTIONS_PER_GAME:
            self.displayResults()
            return
        self.questionNum += 1
        a, b = randomInt(self.level), randomInt(self.level)
        op = decideOperation()
        self.answer = a + b if op == "+" else a - b
        self.attempt = 1
        self.answered = False
        self.displayProblem(f"{a} {op} {b} =")

    def displayProblem(self, problemText):
        """Show the question and get the entry box ready for the answer."""
        self.problemLabel.config(text=problemText)
        self.entry.config(state="normal")
        self.entry.delete(0, "end")
        self.entry.focus_set()
        self.feedbackLabel.config(text="")
        self.submitBtn.config(text="Submit")
        self.updateHeader()

    def updateHeader(self):
        self.qLabel.config(text=f"Question {self.questionNum}/{QUESTIONS_PER_GAME}")
        self.scoreLabel.config(text=f"Score: {self.score}")

        if self.streak >= 10:
            tag = "  UNSTOPPABLE!"
        elif self.streak >= 5:
            tag = "  On fire!"
        elif self.streak >= 3:
            tag = "  Nice!"
        else:
            tag = ""
        self.streakLabel.config(text=f"Streak: {self.streak}{tag}",
                                fg=ORANGE if self.streak > 0 else GREY)

    # answer checking
    def isCorrect(self, userAnswer, correctAnswer, attempt):
        """Check the answer, show an appropriate message, return True/False."""
        correct = userAnswer == correctAnswer
        if correct:
            points = POINTS_FIRST_TRY if attempt == 1 else POINTS_SECOND_TRY
            self.showFeedback(f"Correct!  +{points} points", GREEN)
        elif attempt == 1:
            self.showFeedback("Not quite - try once more!", RED)
        else:
            self.showFeedback(f"Wrong. The answer was {correctAnswer}", RED)
        return correct

    def finishQuestion(self):
        """Lock the answer box; the button now moves on to the next question."""
        self.answered = True
        self.entry.config(state="disabled")
        last = self.questionNum >= QUESTIONS_PER_GAME
        self.submitBtn.config(text="See Results" if last else "Next Question")
        self.updateHeader()

    def submitAnswer(self):
        # question already finished: the button/Enter moves to the next one
        if self.answered:
            self.nextQuestion()
            return

        text = self.entry.get().strip()
        if text in ("", "-"):
            self.showFeedback("Type your answer first", ORANGE)
            return

        if self.isCorrect(int(text), self.answer, self.attempt):
            self.score += POINTS_FIRST_TRY if self.attempt == 1 else POINTS_SECOND_TRY
            self.correctCount += 1
            self.streak += 1
            self.bestStreak = max(self.bestStreak, self.streak)
            self.finishQuestion()
        else:
            # a wrong answer breaks the streak
            self.streak = 0
            if self.attempt == 1:
                self.attempt = 2
                self.entry.delete(0, "end")
                self.entry.focus_set()
                self.updateHeader()
            else:
                self.finishQuestion()

    # results
    def displayResults(self):
        """Show the final score out of 100, a grade, and the play-again prompt."""
        self.clearScreen()
        grade, comment = getRank(self.score)
        gradeColour = {"A+": GREEN, "A": GREEN, "B": PRIMARY, "C": PRIMARY,
                       "D": ORANGE}.get(grade, RED)

        tk.Label(self.screen, text="Quiz complete!", font=(FONT, 24, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(50, 4))
        tk.Label(self.screen, text=grade, font=(FONT, 80, "bold"), bg=BG,
                 fg=gradeColour).pack()
        tk.Label(self.screen, text=f"{self.score} / 100",
                 font=(FONT, 28, "bold"), bg=BG, fg=TEXT).pack()
        tk.Label(self.screen, text=comment, font=(FONT, 14), bg=BG,
                 fg=GREY).pack(pady=(4, 18))

        stats = tk.Frame(self.screen, bg=CARD)
        stats.pack(fill="x", padx=28)
        tk.Label(stats, text=f"Correct answers: {self.correctCount}/{QUESTIONS_PER_GAME}",
                 font=(FONT, 13), bg=CARD, fg=TEXT).pack(pady=(12, 2))
        tk.Label(stats, text=f"Best streak: {self.bestStreak}",
                 font=(FONT, 13, "bold"), bg=CARD, fg=ORANGE).pack(pady=(2, 12))

        tk.Label(self.screen, text="Would you like to play again?",
                 font=(FONT, 13), bg=BG, fg=TEXT).pack(pady=(26, 8))
        self.makeButton(self.screen, "Play Again", self.displayMenu,
                        bg=GREEN).pack(fill="x", padx=28, pady=4)
        self.makeButton(self.screen, "Quit", self.destroy,
                        bg=KEY_BG, fg=TEXT).pack(fill="x", padx=28, pady=4)


if __name__ == "__main__":
    MathsQuiz().mainloop()