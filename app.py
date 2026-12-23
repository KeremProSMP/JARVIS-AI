import sys, subprocess, webbrowser, threading
import requests
from PySide6.QtCore import QThread, Signal, QSettings
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QTextEdit,QLineEdit,QPushButton,QDialog,QFormLayout,QDialogButtonBox,QCheckBox,QMessageBox
DEFAULT_URL="https://api.openai.com/v1"; DEFAULT_MODEL="gpt-4o-mini"
SYSTEM="Sen JARVIS adında Türkçe konuşan yardımcı bir yapay zekâsısın. Açık, nazik ve doğru cevap ver; bilmediğin şeyi uydurma."
class Config(QDialog):
 def __init__(self,s,p=None):
  super().__init__(p); self.s=s; self.setWindowTitle("JARVIS • Ayarlar"); self.setMinimumWidth(440); l=QVBoxLayout(self); f=QFormLayout()
  self.url=QLineEdit(s.value("url",DEFAULT_URL)); self.model=QLineEdit(s.value("model",DEFAULT_MODEL)); self.key=QLineEdit(s.value("key","")); self.key.setEchoMode(QLineEdit.Password)
  f.addRow("API adresi:",self.url); f.addRow("Model:",self.model); f.addRow("API anahtarı:",self.key); l.addLayout(f)
  n=QLabel("OpenAI uyumlu servis bilgilerini gir. API anahtarın bu bilgisayarda saklanır, GitHub'a gönderilmez."); n.setWordWrap(True); l.addWidget(n)
  b=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel); b.accepted.connect(self.accept); b.rejected.connect(self.reject); l.addWidget(b)
 def accept(self):
  if not self.url.text().strip() or not self.model.text().strip(): QMessageBox.warning(self,"Eksik bilgi","API adresi ve model adı gerekli."); return
  self.s.setValue("url",self.url.text().strip().rstrip("/")); self.s.setValue("model",self.model.text().strip()); self.s.setValue("key",self.key.text().strip()); super().accept()
class AI(QThread):
 ok=Signal(str); fail=Signal(str)
 def __init__(self,url,model,key,h): super().__init__(); self.url=url; self.model=model; self.key=key; self.h=h
 def run(self):
  try:
   headers={"Content-Type":"application/json"}
   if self.key: headers["Authorization"]="Bearer "+self.key
   r=requests.post(self.url+"/chat/completions",headers=headers,json={"model":self.model,"messages":[{"role":"system","content":SYSTEM}]+self.h,"temperature":0.65,"max_tokens":900},timeout=90); r.raise_for_status()
   a=r.json()["choices"][0]["message"]["content"]
   if isinstance(a,list): a=" ".join(str(x.get("text","")) for x in a if isinstance(x,dict))
   self.ok.emit(str(a).strip() or "Boş yanıt geldi.")
  except Exception as e: self.fail.emit("Yapay zekâ bağlantı hatası: "+(e.response.text[:400] if getattr(e,"response",None) is not None else str(e)))
class Voice(QThread):
 text=Signal(str); info=Signal(str)
 def run(self):
  try:
   import speech_recognition as sr
   r=sr.Recognizer()
   with sr.Microphone() as src:
    self.info.emit("Dinliyorum…"); r.adjust_for_ambient_noise(src,duration=.5); audio=r.listen(src,timeout=7,phrase_time_limit=12)
   self.text.emit(r.recognize_google(audio,language="tr-TR"))
  except Exception as e: self.info.emit("Ses tanınamadı. Mikrofonu ve interneti kontrol et: "+str(e)[:100])
class Window(QMainWindow):
 def __init__(self):
  super().__init__(); self.s=QSettings("RexStudios","JARVIS"); self.hist=[]; self.setWindowTitle("JARVIS • Masaüstü Yapay Zekâ"); self.resize(960,680); self.setMinimumSize(720,500)
  self.setStyleSheet("QMainWindow,QWidget{background:#0b1020;color:#e8eefc} QLabel#brand{color:#67e8f9;font-size:28px;font-weight:800} QTextEdit{background:#111a2e;border:1px solid #263653;border-radius:14px;padding:14px;color:#e8eefc;font-size:14px} QLineEdit{background:#111a2e;border:1px solid #334766;border-radius:12px;padding:13px;color:white} QPushButton{background:#0e7490;color:white;border:0;border-radius:11px;padding:12px 17px;font-weight:700} QPushButton#secondary{background:#1e293b;border:1px solid #334155}")
  root=QWidget(); self.setCentralWidget(root); v=QVBoxLayout(root); v.setContentsMargins(24,20,24,22); h=QHBoxLayout(); title=QVBoxLayout(); brand=QLabel("JARVIS"); brand.setObjectName("brand"); title.addWidget(brand); title.addWidget(QLabel("REX STUDIOS • PERSONAL AI")); h.addLayout(title); h.addStretch()
  self.status=QLabel("● Hazır"); h.addWidget(self.status); cfg=QPushButton("⚙ Ayarlar"); cfg.setObjectName("secondary"); cfg.clicked.connect(self.config); h.addWidget(cfg); v.addLayout(h)
  self.chat=QTextEdit(); self.chat.setReadOnly(True); self.chat.append("<b style='color:#67e8f9'>JARVIS</b><br>Merhaba! Ben JARVIS. Bana Türkçe yazabilir veya konuşabilirsin."); v.addWidget(self.chat,1)
  v.addWidget(QLabel("Örnek: Not Defteri'ni aç • Hesap makinesini aç • YouTube aç"))
  row=QHBoxLayout(); self.entry=QLineEdit(); self.entry.setPlaceholderText("JARVIS'e bir şey yaz…"); self.entry.returnPressed.connect(self.send); row.addWidget(self.entry,1)
  mic=QPushButton("🎙 Konuş"); mic.setObjectName("secondary"); mic.clicked.connect(self.listen); row.addWidget(mic); self.btn=QPushButton("Gönder ➤"); self.btn.clicked.connect(self.send); row.addWidget(self.btn); v.addLayout(row)
  self.voicebox=QCheckBox("Yanıtları sesli oku"); self.voicebox.setChecked(True); v.addWidget(self.voicebox)
 def add(self,who,msg):
  msg=msg.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\n","<br>"); c="#67e8f9" if who=="JARVIS" else "#a5b4fc"; self.chat.append(f'<br><b style="color:{c}">{who}</b><br>{msg}')
 def send(self):
  t=self.entry.text().strip()
  if not t or (hasattr(self,"ai") and self.ai.isRunning()): return
  self.entry.clear(); self.add("SEN",t); self.hist.append({"role":"user","content":t})
  if self.local(t): return
  url=self.s.value("url",DEFAULT_URL); key=self.s.value("key","")
  if not key and "localhost" not in url and "127.0.0.1" not in url: self.add("JARVIS","Önce Ayarlar bölümünden API adresi, model ve API anahtarını gir."); self.hist.pop(); return
  self.btn.setDisabled(True); self.status.setText("Yanıt hazırlanıyor…"); self.ai=AI(url,self.s.value("model",DEFAULT_MODEL),key,self.hist[-16:]); self.ai.ok.connect(self.answer); self.ai.fail.connect(self.error); self.ai.start()
 def local(self,t):
  x=t.lower(); apps=[("not defteri","notepad.exe"),("notepad","notepad.exe"),("hesap makinesi","calc.exe"),("paint","mspaint.exe"),("dosya gezgini","explorer.exe")]
  for name,exe in apps:
   if name in x and ("aç" in x or "ac" in x):
    try: subprocess.Popen([exe],shell=False); self.add("JARVIS",name.title()+" açılıyor.")
    except Exception as e: self.add("JARVIS",str(e))
    return True
  if "youtube aç" in x: webbrowser.open("https://www.youtube.com"); self.add("JARVIS","YouTube'u açıyorum."); return True
  if "google aç" in x: webbrowser.open("https://www.google.com"); self.add("JARVIS","Google'ı açıyorum."); return True
  return False
 def answer(self,a):
  self.hist.append({"role":"assistant","content":a}); self.add("JARVIS",a); self.btn.setDisabled(False); self.status.setText("● Hazır")
  if self.voicebox.isChecked(): self.speak(a)
 def error(self,e):
  self.add("JARVIS",e); self.hist.pop(); self.btn.setDisabled(False); self.status.setText("● Bağlantı bekleniyor")
 def config(self):
  if Config(self.s,self).exec(): self.add("JARVIS","Ayarlar kaydedildi.")
 def listen(self):
  self.v=Voice(); self.v.info.connect(self.status.setText); self.v.info.connect(lambda x:self.add("JARVIS",x) if not x.startswith("Dinliyorum") else None); self.v.text.connect(lambda x:(self.entry.setText(x),self.send())); self.v.start()
 def speak(self,t):
  def run():
   try:
    import pyttsx3
    e=pyttsx3.init(); e.setProperty("rate",175)
    for voice in e.getProperty("voices"):
     if any(k in (voice.name+" "+voice.id).lower() for k in ["turkish","türk","tr-"]): e.setProperty("voice",voice.id); break
    e.say(t[:1500]); e.runAndWait()
   except Exception: pass
  threading.Thread(target=run,daemon=True).start()
if __name__=="__main__":
 app=QApplication(sys.argv); app.setApplicationName("JARVIS"); app.setOrganizationName("RexStudios"); app.setFont(QFont("Segoe UI",10)); w=Window(); w.show(); sys.exit(app.exec())

# Build trigger: JARVIS Windows installer
