import os
import random
import tkinter as tk

JOKES_FILENAME = "randomJokes.txt"

FONT = "Helvetica"
BG = "#F4F6FB"
CARD = "#FFFFFF"
TEXT = "#1F2937"
GREY = "#6B7280"
ORANGE = "#F59E0B"
LIGHT = "#E3E8F5"

# Colours changes randomly for every new joke
ACCENTS = ["#E837CB", "#2EAD6B", "#E5484D", "#9B5DE5", "#0E9AA7", "#D6336C"]

INTROS = [
    "Okay, take a look at this...",
    "Get ready to groan...",
    "Here's a good one...",
    "Ah, I love this one...",
    "Ready? Here we go...",
    "You're going to like this one...",
    "Warming up my comedy circuits...",
]

REACTIONS = [
    " Ba dum tss!",
    " Classic!",
    " That one hurt...",
    " Groan...",
    " Nailed it!",
    " I'm still laughing!",
    " Tadaaa!",
]


# file handling
def findJokesFile():
    """Return the path of randomJokes.txt, or None if it can't be found."""
    here = os.path.dirname(os.path.abspath(__file__))
    cwd = os.getcwd()
    for folder in (os.path.join(here, "resources"), here,
                   os.path.join(cwd, "resources"), cwd):
        path = os.path.join(folder, JOKES_FILENAME)
        if os.path.isfile(path):
            return path
    return None


def loadJokes(path):
    """Read the file and return a list of (setup, punchline) tuples."""
    jokes = []
    with open(path, encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            setup, mark, punchline = line.strip().partition("?")
            if mark and punchline.strip():        
                jokes.append((setup.strip() + "?", punchline.strip()))
    return jokes


def drawJoke(deck, jokes, previous=None):
    """
    Take the next joke from a shuffled deck. When the deck is empty it is
    refilled and reshuffled. Returns (joke, reshuffled).
    """
    reshuffled = False
    if not deck:
        deck.extend(jokes)
        random.shuffle(deck)
        reshuffled = True
        if len(deck) > 1 and deck[-1] == previous:  
            deck[0], deck[-1] = deck[-1], deck[0]
    return deck.pop(), reshuffled


def pickDifferent(options, previous=None):
    """Random choice that avoids repeating the previous pick."""
    choices = [option for option in options if option != previous] or options
    return random.choice(choices)


# the app
class JokeAssistant(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Alexa Joke Assistant")
        self.geometry("460x600")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.jokes = []
        self.deck = []
        self.current = None
        self.accent = ACCENTS[0]
        self.intro = None
        self.reaction = None
        self.told = 0

        self.buildWidgets()
        self.loadJokeFile()

    def makeButton(self, text, command, bg, fg="white"):
        button = tk.Button(self, text=text, command=command, bg=bg, fg=fg,
                           activebackground=bg, activeforeground=fg,
                           font=(FONT, 14, "bold"), relief="flat", bd=0,
                           pady=10, cursor="hand2", state="disabled")
        button.pack(fill="x", padx=30, pady=5)
        return button

    def buildWidgets(self):
        tk.Label(self, text="Alexa Joke Assistant", font=(FONT, 22, "bold"),
                 bg=BG, fg=TEXT).pack(pady=(20, 4))
        self.introLabel = tk.Label(self, text="", font=(FONT, 12, "italic"),
                                   bg=BG, fg=GREY)
        self.introLabel.pack(pady=(0, 8))

        self.card = tk.Frame(self, bg=CARD, highlightthickness=3,
                             highlightbackground=self.accent)
        self.card.pack(fill="x", padx=30, pady=(0, 14))
        self.setupLabel = tk.Label(self.card, text="Ask me for a joke!",
                                   font=(FONT, 15, "bold"), bg=CARD, fg=TEXT,
                                   wraplength=360, justify="center", height=3)
        self.setupLabel.pack(fill="x", padx=16, pady=(12, 0))
        self.punchlineLabel = tk.Label(self.card, text="",
                                       font=(FONT, 15, "italic"), bg=CARD,
                                       fg=self.accent, wraplength=360,
                                       justify="center", height=3)
        self.punchlineLabel.pack(fill="x", padx=16)
        self.reactionLabel = tk.Label(self.card, text="", font=(FONT, 14, "bold"),
                                      bg=CARD, fg=GREY)
        self.reactionLabel.pack(pady=(0, 12))

        self.tellBtn = self.makeButton("Alexa tell me a Joke", self.tellJoke,
                                       self.accent)
        self.punchBtn = self.makeButton("Show Punchline", self.showPunchline,
                                        ORANGE)
        self.nextBtn = self.makeButton("Next Joke", self.nextJoke, self.accent)
        self.quitBtn = self.makeButton("Quit", self.destroy, LIGHT, fg=TEXT)
        self.quitBtn.config(state="normal")

        self.counterLabel = tk.Label(self, text="", font=(FONT, 10), bg=BG,
                                     fg=GREY)
        self.counterLabel.pack(pady=(6, 0))

    def loadJokeFile(self):
        path = findJokesFile()
        if path is None:
            self.setupLabel.config(
                text=f"Couldn't find {JOKES_FILENAME}.\n"
                     f"Put it in a 'resources' folder next to this program.",
                fg=ORANGE)
            return
        self.jokes = loadJokes(path)
        if not self.jokes:
            self.setupLabel.config(
                text=f"{JOKES_FILENAME} has no usable jokes.", fg=ORANGE)
            return
        self.tellBtn.config(state="normal")
        self.updateCounter()

    # helpers
    def setAccent(self, colour):
        """Re colour the card border, text and the Alexa / Next buttons."""
        self.accent = colour
        self.card.config(highlightbackground=colour)
        self.setupLabel.config(fg=colour)
        self.punchlineLabel.config(fg=colour)
        for button in (self.tellBtn, self.nextBtn):
            button.config(bg=colour, activebackground=colour)

    def updateCounter(self, note=""):
        text = f"Jokes told: {self.told}    {len(self.jokes)} in the collection"
        self.counterLabel.config(text=f"{note}  {text}".strip())

    # the actions
    def tellJoke(self):
        """First joke: triggered by the 'Alexa tell me a Joke' button."""
        self.tellBtn.config(state="disabled")
        self.nextJoke()

    def nextJoke(self):
        """Draw a random joke and show only its setup."""
        self.current, reshuffled = drawJoke(self.deck, self.jokes, self.current)
        self.told += 1
        setup, _ = self.current

        self.intro = pickDifferent(INTROS, self.intro)
        self.introLabel.config(text=self.intro)
        self.setAccent(pickDifferent(ACCENTS, self.accent))
        self.setupLabel.config(text=setup)
        self.punchlineLabel.config(text="")
        self.reactionLabel.config(text="")
        self.punchBtn.config(state="normal")
        self.nextBtn.config(state="normal")

        # announce a reshuffle only after a full pass through the collection
        self.updateCounter("Reshuffled!" if reshuffled and self.told > 1 else "")

    def showPunchline(self):
        """Reveal the punchline below the setup, with a random reaction."""
        if self.current is None:
            return
        _, punchline = self.current
        self.reaction = pickDifferent(REACTIONS, self.reaction)
        self.punchlineLabel.config(text=punchline)
        self.reactionLabel.config(text=self.reaction)
        self.punchBtn.config(state="disabled")


if __name__ == "__main__":
    JokeAssistant().mainloop()
    