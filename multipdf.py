import os
import whisper
import ollama
import pyttsx3
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
from pypdf import PdfReader
from tkinter import *
from tkinter import filedialog, scrolledtext, messagebox

# -------------------------
# Whisper Model
# -------------------------
print("Loading Whisper...")
model = whisper.load_model("base")

# -------------------------
# Text To Speech
# -------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    engine.say(text)
    engine.runAndWait()

# -------------------------
# Voice Recording
# -------------------------
def record_audio():
    fs = 16000
    duration = 10

    status_label.config(text="Speak Job Description...")

    recording = sd.rec(
        int(duration * fs),
        samplerate=fs,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    wav.write("job.wav", fs, recording)

    status_label.config(text="Converting Voice To Text...")

    result = model.transcribe("job.wav")
    jd = result["text"]

    jd_box.delete("1.0", END)
    jd_box.insert(END, jd)

    speak("Job description recorded")

# -------------------------
# Upload Resumes
# -------------------------
resume_files = []

def upload_resumes():
    global resume_files

    files = filedialog.askopenfilenames(
        title="Select Resume PDFs",
        filetypes=[("PDF Files", "*.pdf")]
    )

    resume_files = list(files)

    resume_list.delete(0, END)

    for f in resume_files:
        resume_list.insert(END, os.path.basename(f))

# -------------------------
# Read PDF
# -------------------------
def extract_pdf_text(pdf_path):
    text = ""

    try:
        reader = PdfReader(pdf_path)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text

    except:
        pass

    return text

# -------------------------
# Resume Analysis
# -------------------------
def analyze_resumes():

    if not resume_files:
        messagebox.showerror("Error", "Upload resumes first")
        return

    job_description = jd_box.get("1.0", END).strip()

    if not job_description:
        messagebox.showerror("Error", "Provide Job Description")
        return

    result_box.delete("1.0", END)

    best_candidate = ""
    best_score = 0

    for pdf in resume_files:

        resume_text = extract_pdf_text(pdf)

        prompt = f"""
        You are an HR manager.

        Job Description:
        {job_description}

        Resume:
        {resume_text}

        Give output in format:

        Candidate Name:
        Match Percentage:
        Skills:
        Experience:
        Reason:
        """

        response = ollama.chat(
            model="llama3",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        output = response["message"]["content"]

        result_box.insert(
            END,
            f"\n{'='*60}\n"
        )

        result_box.insert(
            END,
            os.path.basename(pdf) + "\n\n"
        )

        result_box.insert(
            END,
            output + "\n"
        )

        try:
            import re

            match = re.search(
                r'(\d+)\s*%',
                output
            )

            if match:

                score = int(match.group(1))

                if score > best_score:
                    best_score = score
                    best_candidate = os.path.basename(pdf)

        except:
            pass

    final_result = f"""
Best Candidate:
{best_candidate}

Match Score:
{best_score}%
"""

    result_box.insert(
        END,
        f"\n{'='*60}\n"
    )

    result_box.insert(
        END,
        final_result
    )

    speak(final_result)

# -------------------------
# GUI
# -------------------------
root = Tk()
root.title("AI Resume Voice Agent")
root.geometry("1000x700")

Label(
    root,
    text="Multi Resume Voice Agent",
    font=("Arial", 18, "bold")
).pack(pady=10)

Button(
    root,
    text="Upload Resumes",
    command=upload_resumes,
    bg="lightblue"
).pack(pady=5)

resume_list = Listbox(root, height=5)
resume_list.pack(fill="x", padx=10)

Button(
    root,
    text="Speak Job Description",
    command=record_audio,
    bg="lightgreen"
).pack(pady=10)

status_label = Label(
    root,
    text="Ready",
    fg="blue"
)
status_label.pack()

Label(
    root,
    text="Job Description"
).pack()

jd_box = scrolledtext.ScrolledText(
    root,
    height=8
)
jd_box.pack(fill="x", padx=10)

Button(
    root,
    text="Analyze Resumes",
    command=analyze_resumes,
    bg="orange"
).pack(pady=10)

Label(
    root,
    text="Results"
).pack()

result_box = scrolledtext.ScrolledText(
    root,
    height=15
)
result_box.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)

root.mainloop()