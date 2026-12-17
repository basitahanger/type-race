"""
TYPE//RACE - a typing speed test built with Python and Tkinter.

How the file is organised
  1. Constants          - colors, fonts and the time limit.
  2. Calculation helpers - plain functions with NO GUI code, so they are easy to test.
  3. RoundedButton       - a small custom button drawn on a Canvas (looks rounded).
  4. TypeRaceApp         - the main window: UI, timer, typing checks, results.
  5. main()              - creates the window and starts the app.
"""

import time
import tkinter as tk
from tkinter import ttk

from passages import get_random_passage

# --------------------------------------------------------------------------
# 1. Constants
# --------------------------------------------------------------------------

# The three required colors.
BACKGROUND = "#F4D4E6"   # soft pink window background
ACCENT = "#CC498F"       # magenta for buttons, highlights, progress
PRIMARY = "#202020"      # charcoal text

# Supporting shades made from the palette above (tints/shades only, no new hues).
CARD = "#FBEAF3"          # lighter tint of the background for panels
ACCENT_HOVER = "#B13A7B"  # slightly darker accent for hover
ACCENT_DISABLED = "#E3A5C9"  # faded accent for disabled buttons
WHITE = "#FFFFFF"

FONT_FAMILY = "Segoe UI"
MONO_FAMILY = "Consolas"

TIME_LIMIT_SECONDS = 60  # default test length
TICK_MS = 200            # how often update_timer runs (see the comments there)


# --------------------------------------------------------------------------
# 2. Calculation helpers (no GUI code in this section)
# --------------------------------------------------------------------------

def count_characters(target, typed):
    """Compare what was typed with the target passage.

    Returns (correct, incorrect).
    A typed character is correct only if it matches the target character at the
    SAME position. Characters the user has not reached yet are NOT counted as
    errors, because we only loop over the characters that were actually typed.
    """
    correct = 0
    incorrect = 0
    for position, typed_char in enumerate(typed):
        if position < len(target) and typed_char == target[position]:
            correct += 1
        else:
            incorrect += 1
    return correct, incorrect


def calculate_wpm(correct_characters, elapsed_seconds):
    """Words per minute using the standard "one word = 5 characters" rule.

        wpm = (correct_characters / 5) / elapsed_minutes

    Returns 0.0 when no time has passed, which avoids dividing by zero.
    """
    if elapsed_seconds <= 0:
        return 0.0
    elapsed_minutes = elapsed_seconds / 60
    return (correct_characters / 5) / elapsed_minutes


def calculate_accuracy(correct_characters, total_typed_characters):
    """Accuracy as a percentage.

        accuracy = (correct_characters / total_typed_characters) * 100

    With nothing typed yet we return 0.0 instead of dividing by zero.
    """
    if total_typed_characters <= 0:
        return 0.0
    return (correct_characters / total_typed_characters) * 100


# --------------------------------------------------------------------------
# 3. RoundedButton
# --------------------------------------------------------------------------

class RoundedButton(tk.Canvas):
    """A button with rounded ends. Tkinter's normal Button cannot do this."""

    def __init__(self, parent, text, command, width=180, height=46,
                 parent_bg=BACKGROUND):
        super().__init__(parent, width=width, height=height, bg=parent_bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.command = command
        self.enabled = True
        self.button_width = width
        self.button_height = height

        # A pill shape = a rectangle in the middle plus a circle on each end.
        # All three pieces share the tag "shape" so we can recolor them together.
        r = height // 2
        self.create_oval(0, 0, height, height, fill=ACCENT, outline=ACCENT, tags="shape")
        self.create_oval(width - height, 0, width, height, fill=ACCENT,
                         outline=ACCENT, tags="shape")
        self.create_rectangle(r, 0, width - r, height, fill=ACCENT,
                              outline=ACCENT, tags="shape")
        self.label = self.create_text(width // 2, height // 2, text=text,
                                      fill=WHITE,
                                      font=(FONT_FAMILY, 12, "bold"))

        self.bind("<Enter>", lambda e: self._paint(ACCENT_HOVER))
        self.bind("<Leave>", lambda e: self._paint(ACCENT))
        self.bind("<Button-1>", self._on_click)

    def _paint(self, color):
        """Change the fill color, but only while the button is enabled."""
        if self.enabled:
            self.itemconfig("shape", fill=color, outline=color)

    def _on_click(self, event):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, enabled):
        """Turn the button on or off and update how it looks."""
        self.enabled = enabled
        color = ACCENT if enabled else ACCENT_DISABLED
        self.itemconfig("shape", fill=color, outline=color)
        self.config(cursor="hand2" if enabled else "arrow")


# --------------------------------------------------------------------------
# 4. The application
# --------------------------------------------------------------------------

class TypeRaceApp:
    """Builds the window and runs the typing test."""

    def __init__(self, root):
        self.root = root

        # ---- test state ----
        self.target_text = ""     # the passage the user must type
        self.is_running = False   # True only while a test is in progress
        self.is_finished = False  # True after finish_test() has run
        self.start_time = None    # time.monotonic() value when the test began
        self.timer_id = None      # id returned by root.after(), needed to cancel

        self.setup_ui()
        self.load_new_passage()

    # ------------------------------------------------------------------ UI

    def setup_ui(self):
        """Create every widget once. Later code only changes their contents."""
        self.root.title("TYPE//RACE")
        self.root.configure(bg=BACKGROUND)
        self.root.geometry("980x860")
        self.root.minsize(900, 800)

        # Style for the progress bar (the 'clam' theme lets us set colors).
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Race.Horizontal.TProgressbar", troughcolor=CARD,
                        background=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT,
                        bordercolor=BACKGROUND, thickness=10)

        outer = tk.Frame(self.root, bg=BACKGROUND)
        outer.pack(fill="both", expand=True, padx=40, pady=24)

        # ---- header ----
        tk.Label(outer, text="TYPE//RACE", bg=BACKGROUND, fg=PRIMARY,
                 font=(FONT_FAMILY, 34, "bold")).pack()
        tk.Label(outer, text="Test your speed. Improve your accuracy.",
                 bg=BACKGROUND, fg=PRIMARY,
                 font=(FONT_FAMILY, 12)).pack(pady=(0, 16))

        # ---- statistics row ----
        stats_row = tk.Frame(outer, bg=BACKGROUND)
        stats_row.pack(fill="x", pady=(0, 14))
        self.stat_labels = {}
        stat_names = [("timer", "TIME LEFT"), ("wpm", "WPM"),
                      ("accuracy", "ACCURACY"), ("correct", "CORRECT"),
                      ("incorrect", "INCORRECT")]
        for column, (key, caption) in enumerate(stat_names):
            stats_row.columnconfigure(column, weight=1, uniform="stats")
            card = tk.Frame(stats_row, bg=CARD, highlightbackground=ACCENT,
                            highlightthickness=1)
            card.grid(row=0, column=column, padx=5, sticky="ew")
            value = tk.Label(card, text="-", bg=CARD, fg=ACCENT,
                             font=(FONT_FAMILY, 22, "bold"))
            value.pack(pady=(8, 0))
            tk.Label(card, text=caption, bg=CARD, fg=PRIMARY,
                     font=(FONT_FAMILY, 9, "bold")).pack(pady=(0, 8))
            self.stat_labels[key] = value

        # ---- passage display ----
        passage_card = tk.Frame(outer, bg=CARD, highlightbackground=ACCENT,
                                highlightthickness=1)
        passage_card.pack(fill="x", pady=(0, 10))
        self.passage_box = tk.Text(
            passage_card, height=6, wrap="word", bg=CARD, fg=PRIMARY,
            font=(MONO_FAMILY, 15), relief="flat", padx=16, pady=12,
            cursor="arrow", spacing1=2, spacing2=4, state="disabled",
            highlightthickness=0, bd=0)
        self.passage_box.pack(fill="x")
        # Tags let us color individual characters.
        self.passage_box.tag_configure("correct", foreground=ACCENT)
        self.passage_box.tag_configure("incorrect", background=ACCENT,
                                       foreground=WHITE)
        self.passage_box.tag_configure("current", background=BACKGROUND,
                                       underline=True)

        # ---- progress bar ----
        self.progress = ttk.Progressbar(outer, style="Race.Horizontal.TProgressbar",
                                        maximum=100, mode="determinate")
        self.progress.pack(fill="x", pady=(0, 10))

        # ---- the area below: typing box OR results (they share this spot) ----
        self.swap_area = tk.Frame(outer, bg=BACKGROUND)
        self.swap_area.pack(fill="both", expand=True)

        self.typing_card = tk.Frame(self.swap_area, bg=CARD,
                                    highlightbackground=ACCENT,
                                    highlightcolor=ACCENT,  # ring color while typing
                                    highlightthickness=1)
        self.typing_card.pack(fill="both", expand=True)
        self.input_box = tk.Text(
            self.typing_card, height=6, wrap="word", bg=CARD, fg=PRIMARY,
            insertbackground=ACCENT, font=(MONO_FAMILY, 15), relief="flat",
            padx=16, pady=12, spacing1=2, spacing2=4,
            state="disabled", selectbackground=ACCENT, selectforeground=WHITE,
            highlightthickness=0, bd=0)
        self.input_box.pack(fill="both", expand=True)
        self.input_box.bind("<KeyRelease>", self.check_typing)
        # Block pasting and new lines so the test stays honest and one-line.
        self.input_box.bind("<<Paste>>", lambda e: "break")
        self.input_box.bind("<Button-2>", lambda e: "break")
        self.input_box.bind("<Return>", lambda e: "break")

        self.results_card = self._build_results_card()  # created hidden

        # ---- control buttons ----
        controls = tk.Frame(outer, bg=BACKGROUND)
        controls.pack(pady=(14, 0))
        self.start_button = RoundedButton(controls, "Start Test", self.start_test)
        self.start_button.pack(side="left", padx=8)
        self.reset_button = RoundedButton(controls, "Reset / Try Again",
                                          self.reset_test, width=210)
        self.reset_button.pack(side="left", padx=8)

        self.hint_label = tk.Label(outer, text="", bg=BACKGROUND, fg=PRIMARY,
                                   font=(FONT_FAMILY, 10))
        self.hint_label.pack(pady=(8, 0))

    def _build_results_card(self):
        """Build the results panel. It is only shown when a test finishes."""
        card = tk.Frame(self.swap_area, bg=CARD, highlightbackground=ACCENT,
                        highlightthickness=1)
        self.result_title = tk.Label(card, text="", bg=CARD, fg=ACCENT,
                                     font=(FONT_FAMILY, 20, "bold"))
        self.result_title.pack(pady=(18, 10))

        grid = tk.Frame(card, bg=CARD)
        grid.pack(pady=4)
        self.result_labels = {}
        items = [("wpm", "WPM"), ("accuracy", "ACCURACY"),
                 ("correct", "CORRECT"), ("incorrect", "INCORRECT"),
                 ("time", "TIME TAKEN")]
        for column, (key, caption) in enumerate(items):
            box = tk.Frame(grid, bg=CARD)
            box.grid(row=0, column=column, padx=18)
            value = tk.Label(box, text="-", bg=CARD, fg=PRIMARY,
                             font=(FONT_FAMILY, 26, "bold"))
            value.pack()
            tk.Label(box, text=caption, bg=CARD, fg=PRIMARY,
                     font=(FONT_FAMILY, 9, "bold")).pack()
            self.result_labels[key] = value

        RoundedButton(card, "Try Another Passage",
                      lambda: self.reset_test(new_passage=True), width=250,
                      parent_bg=CARD).pack(pady=(18, 18))
        return card

    # ------------------------------------------------------------ passages

    def load_new_passage(self):
        """Pick a random passage and show it (never the same one twice in a row)."""
        try:
            self.target_text = get_random_passage(exclude=self.target_text)
        except Exception as error:  # e.g. passages.py was edited incorrectly
            print(f"Could not load a passage: {error}")
            self.target_text = "The quick brown fox jumps over the lazy dog."
        self.highlight_passage("")

    def highlight_passage(self, typed):
        """Redraw the passage, coloring each character by how it was typed.

        correct   -> magenta text
        incorrect -> magenta background with white text
        current   -> the next character to type gets an underline
        pending   -> normal charcoal text
        """
        box = self.passage_box
        box.config(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", self.target_text)
        for position, typed_char in enumerate(typed[:len(self.target_text)]):
            tag = "correct" if typed_char == self.target_text[position] else "incorrect"
            box.tag_add(tag, f"1.0+{position}c", f"1.0+{position + 1}c")
        if len(typed) < len(self.target_text):
            box.tag_add("current", f"1.0+{len(typed)}c", f"1.0+{len(typed) + 1}c")
        box.config(state="disabled")

    # --------------------------------------------------------------- timer

    def start_test(self):
        """Begin a test: record the start time and launch the timer loop."""
        if self.is_running or self.is_finished:
            return  # ignore a second click so two timer loops can never exist

        self.cancel_timer()  # safety net: make sure no old callback is pending
        self.is_running = True
        self.start_time = time.monotonic()

        self.start_button.set_enabled(False)
        self.input_box.config(state="normal")
        self.input_box.focus_set()
        self.hint_label.config(text="Go! Type the passage above.")

        self.update_timer()  # first tick; it schedules all later ticks itself

    def update_timer(self):
        """One tick of the timer loop.

        TIMER LIFECYCLE
          1. start_test() calls update_timer() once.
          2. update_timer() measures the real elapsed time with timestamps. It
             does not count ticks, because after() is only "at least this many
             milliseconds", not an exact promise.
          3. If time remains, it asks Tkinter to call it again with after() and
             SAVES the returned id in self.timer_id.
          4. If time is up it calls finish_test() and does NOT schedule again.
          5. cancel_timer() uses the saved id with after_cancel() when the test
             finishes or is reset, so no stale callback survives.
        """
        self.timer_id = None  # the callback that called us has now fired
        if not self.is_running:
            return  # a late callback from an old test does nothing

        elapsed = time.monotonic() - self.start_time
        remaining = max(0.0, TIME_LIMIT_SECONDS - elapsed)
        self.stat_labels["timer"].config(text=f"{int(remaining + 0.999)}s")
        self.refresh_live_stats()

        if remaining <= 0:
            self.finish_test(reason="time")
        else:
            self.timer_id = self.root.after(TICK_MS, self.update_timer)

    def cancel_timer(self):
        """Cancel the pending after() callback, if there is one."""
        if self.timer_id is not None:
            try:
                self.root.after_cancel(self.timer_id)
            except tk.TclError:
                pass  # already gone, nothing to cancel
            self.timer_id = None

    # -------------------------------------------------------------- typing

    def get_typed_text(self):
        """Return the text currently in the typing box ('' when empty)."""
        return self.input_box.get("1.0", "end-1c")

    def check_typing(self, event=None):
        """Called after every key press: update colors, stats and progress."""
        if not self.is_running:
            return  # typing is ignored before the test starts / after it ends

        typed = self.get_typed_text()
        if len(typed) > len(self.target_text):
            # Never allow more characters than the passage has.
            typed = typed[:len(self.target_text)]
            self.input_box.delete("1.0", "end")
            self.input_box.insert("1.0", typed)

        self.highlight_passage(typed)
        self.refresh_live_stats()
        self.progress["value"] = len(typed) / len(self.target_text) * 100

        if len(typed) >= len(self.target_text):
            self.finish_test(reason="completed")

    def refresh_live_stats(self):
        """Update the WPM, accuracy and character counters while typing."""
        typed = self.get_typed_text()
        correct, incorrect = count_characters(self.target_text, typed)
        elapsed = time.monotonic() - self.start_time if self.start_time else 0
        elapsed = min(elapsed, TIME_LIMIT_SECONDS)

        self.stat_labels["wpm"].config(text=f"{calculate_wpm(correct, elapsed):.0f}")
        self.stat_labels["accuracy"].config(
            text=f"{calculate_accuracy(correct, len(typed)):.0f}%")
        self.stat_labels["correct"].config(text=str(correct))
        self.stat_labels["incorrect"].config(text=str(incorrect))

    # -------------------------------------------------------------- finish

    def finish_test(self, reason="completed"):
        """End the test, lock the input and show the results panel."""
        if self.is_finished:
            return  # already finished (e.g. completed and timed out together)

        self.is_finished = True
        self.is_running = False
        self.cancel_timer()

        # Use the real elapsed time, but never more than the time limit.
        elapsed = min(time.monotonic() - self.start_time, TIME_LIMIT_SECONDS)
        typed = self.get_typed_text()
        correct, incorrect = count_characters(self.target_text, typed)
        wpm = calculate_wpm(correct, elapsed)
        accuracy = calculate_accuracy(correct, len(typed))

        self.input_box.config(state="disabled")  # lock the typing area
        self.highlight_passage(typed)
        self.progress["value"] = min(len(typed) / len(self.target_text) * 100, 100)

        # Freeze the live statistics at their final values.
        self.stat_labels["timer"].config(text=f"{max(0, TIME_LIMIT_SECONDS - int(elapsed))}s")
        self.stat_labels["wpm"].config(text=f"{wpm:.0f}")
        self.stat_labels["accuracy"].config(text=f"{accuracy:.0f}%")
        self.stat_labels["correct"].config(text=str(correct))
        self.stat_labels["incorrect"].config(text=str(incorrect))

        # Fill in and show the results panel.
        self.result_title.config(
            text="Passage complete!" if reason == "completed" else "Time's up!")
        self.result_labels["wpm"].config(text=f"{wpm:.0f}")
        self.result_labels["accuracy"].config(text=f"{accuracy:.1f}%")
        self.result_labels["correct"].config(text=str(correct))
        self.result_labels["incorrect"].config(text=str(incorrect))
        self.result_labels["time"].config(text=f"{elapsed:.1f}s")
        self.typing_card.pack_forget()
        self.results_card.pack(fill="both", expand=True)
        self.hint_label.config(text="Press Reset / Try Again to retry this passage.")

    # --------------------------------------------------------------- reset

    def reset_test(self, new_passage=False):
        """Return to the ready state.

        new_passage=False -> retry the same passage (Reset / Try Again button)
        new_passage=True  -> load a different passage (Try Another Passage)
        """
        self.cancel_timer()  # kill any pending callback first
        self.is_running = False
        self.is_finished = False
        self.start_time = None

        # Clear the typing box completely.
        self.input_box.config(state="normal")
        self.input_box.delete("1.0", "end")
        self.input_box.config(state="disabled")

        # Swap the results panel back for the typing box.
        self.results_card.pack_forget()
        self.typing_card.pack(fill="both", expand=True)

        if new_passage:
            self.load_new_passage()
        else:
            self.highlight_passage("")

        for key in ("wpm", "accuracy", "correct", "incorrect"):
            self.stat_labels[key].config(text="-")
        self.stat_labels["timer"].config(text=f"{TIME_LIMIT_SECONDS}s")
        self.progress["value"] = 0
        self.start_button.set_enabled(True)
        self.hint_label.config(text="Click Start Test, then type the passage.")


# --------------------------------------------------------------------------
# 5. Entry point
# --------------------------------------------------------------------------

def main():
    """Create the window, start the app and hand control to Tkinter."""
    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Could not open a window (is a display available?): {error}")
        return
    app = TypeRaceApp(root)
    app.reset_test()  # puts all labels and buttons into the ready state
    root.mainloop()


if __name__ == "__main__":
    main()
