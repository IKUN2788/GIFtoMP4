import sys
import os
import subprocess
from PyQt5 import QtWidgets, QtCore

class ConverterThread(QtCore.QThread):
    progress = QtCore.pyqtSignal(str, str)
    done = QtCore.pyqtSignal(int, int)

    def __init__(self, files, ffmpeg_path=None):
        super().__init__()
        self.files = files
        self.ffmpeg = ffmpeg_path or "ffmpeg"

    def run(self):
        ok = 0
        fail = 0
        for f in self.files:
            out = os.path.splitext(f)[0] + ".mp4"
            cmd = [
                self.ffmpeg, "-y", "-i", f,
                "-movflags", "faststart",
                "-pix_fmt", "yuv420p",
                "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                out
            ]
            self.progress.emit(f, "开始转换")
            try:
                p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                if p.returncode == 0 and os.path.exists(out):
                    ok += 1
                    self.progress.emit(f, "转换成功")
                else:
                    fail += 1
                    self.progress.emit(f, "转换失败")
            except Exception:
                fail += 1
                self.progress.emit(f, "转换异常")
        self.done.emit(ok, fail)

class MainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("gif转MP4 - 小庄-Python办公")
        self.setAcceptDrops(True)
        self.files = []
        self.init_ui()

    def init_ui(self):
        self.list = QtWidgets.QListWidget()
        self.list.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)

        self.btn_add = QtWidgets.QPushButton("选择GIF")
        self.btn_clear = QtWidgets.QPushButton("清空")
        self.btn_convert = QtWidgets.QPushButton("转换")

        self.lbl_ffmpeg = QtWidgets.QLabel("ffmpeg路径")
        self.ffmpeg_edit = QtWidgets.QLineEdit()
        self.ffmpeg_edit.setPlaceholderText("例如：C:/ffmpeg/bin/ffmpeg.exe 或留空使用系统PATH")
        self.btn_ffmpeg_browse = QtWidgets.QPushButton("选择ffmpeg.exe")

        self.status = QtWidgets.QTextEdit()
        self.status.setReadOnly(True)

        ffmpeg_row = QtWidgets.QHBoxLayout()
        ffmpeg_row.addWidget(self.lbl_ffmpeg)
        ffmpeg_row.addWidget(self.ffmpeg_edit)
        ffmpeg_row.addWidget(self.btn_ffmpeg_browse)

        btns = QtWidgets.QHBoxLayout()
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_clear)
        btns.addStretch()
        btns.addWidget(self.btn_convert)

        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(ffmpeg_row)
        layout.addWidget(self.list)
        layout.addLayout(btns)
        layout.addWidget(self.status)
        self.setLayout(layout)

        self.btn_add.clicked.connect(self.on_add)
        self.btn_clear.clicked.connect(self.on_clear)
        self.btn_convert.clicked.connect(self.on_convert)
        self.btn_ffmpeg_browse.clicked.connect(self.on_browse_ffmpeg)

    def log(self, text):
        self.status.append(text)

    def on_add(self):
        files, _ = QtWidgets.QFileDialog.getOpenFileNames(self, "选择GIF文件", os.getcwd(), "GIF Files (*.gif)")
        self.add_files(files)

    def on_browse_ffmpeg(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "选择ffmpeg.exe", os.getcwd(), "Executable (*.exe);;All Files (*.*)")
        if path:
            self.ffmpeg_edit.setText(path)

    def on_clear(self):
        self.files = []
        self.list.clear()
        self.status.clear()

    def get_ffmpeg_path(self):
        text = self.ffmpeg_edit.text().strip()
        if not text:
            return "ffmpeg"
        if os.path.isdir(text):
            return os.path.join(text, "ffmpeg.exe")
        return text

    def on_convert(self):
        if not self.files:
            QtWidgets.QMessageBox.information(self, "提示", "请先添加GIF文件")
            return
        ffmpeg_path = self.get_ffmpeg_path()
        if not self.ffmpeg_available(ffmpeg_path):
            QtWidgets.QMessageBox.critical(self, "错误", "未检测到ffmpeg，请检查路径或配置到系统PATH")
            return
        self.btn_convert.setEnabled(False)
        self.worker = ConverterThread(self.files[:], ffmpeg_path)
        self.worker.progress.connect(self.on_progress)
        self.worker.done.connect(self.on_done)
        self.worker.start()

    def on_progress(self, f, msg):
        self.log(f + "：" + msg)

    def on_done(self, ok, fail):
        self.btn_convert.setEnabled(True)
        QtWidgets.QMessageBox.information(self, "完成", f"成功 {ok} 个，失败 {fail} 个")

    def add_files(self, files):
        added = 0
        for f in files:
            if not f.lower().endswith(".gif"):
                continue
            if not os.path.exists(f):
                continue
            if f in self.files:
                continue
            self.files.append(f)
            self.list.addItem(f)
            added += 1
        if added:
            self.log(f"添加 {added} 个文件")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        files = []
        for u in urls:
            p = u.toLocalFile()
            if os.path.isdir(p):
                for root, _, names in os.walk(p):
                    for n in names:
                        if n.lower().endswith(".gif"):
                            files.append(os.path.join(root, n))
            else:
                files.append(p)
        self.add_files(files)

    def ffmpeg_available(self, ffmpeg_path):
        try:
            r = subprocess.run([ffmpeg_path, "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return r.returncode == 0
        except Exception:
            return False

def main():
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.resize(800, 500)
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()

