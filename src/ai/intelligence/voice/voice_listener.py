import speech_recognition as sr


class VoiceListener:
    def __init__(self, language="en-IN"):
        self.recognizer = sr.Recognizer()
        self.language = language

    def listen(self, timeout=5):
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source)
            audio = self.recognizer.listen(source, timeout=timeout)

        try:
            return self.recognizer.recognize_google(audio, language=self.language)
        except Exception as e:
            return f"[VOICE_ERROR] {e}"
