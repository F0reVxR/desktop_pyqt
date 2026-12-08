import sys
import datetime
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QApplication, QTextEdit, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QRadioButton, QPushButton, QListWidget, QListWidgetItem,
                             QProgressBar, QButtonGroup, QSlider, QLabel, QMessageBox, QGridLayout)
from my_functions import Funcs

DATA_FILE = "data.csv"

app = QApplication(sys.argv)
root = QWidget()
listWidget = QListWidget()
textEdit = QLineEdit()
grid = QGridLayout()
pushButton = QPushButton()
buttonGroup = QButtonGroup(root)

pushButton.setText('Add task')
pushButton.clicked.connect(
    lambda: Funcs.textToWidget(textEdit, listWidget, buttonGroup.checkedButton())
)

labelDaysList = ['ПН', 'ВТ', 'Ср', 'ЧТ', 'ПТ', 'СБ', 'ВС']

today = datetime.date.today().replace(day=1).weekday()
todayMonth = datetime.date.today().month
todayYear = datetime.date.today().year
monthDict = {0:31, 1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}

startMonth = [monthDict.get(todayMonth - 1) for _ in range(0, today)]
midMonth = [i for i in range(1, monthDict.get(todayMonth) + 1)]
endMonth = [i for i in range(1, 43 -  len(startMonth) - len(midMonth))]

buttonList = startMonth + midMonth + endMonth
print(buttonList)

for j in range(0, len(labelDaysList)):
    label = QLabel()
    label.setText(labelDaysList[j])
    grid.addWidget(label, 0, j)

for i in range(0, len(buttonList)):
    dateButton = QPushButton(str(buttonList[i]))
    dateButton.setCheckable(True)
    dateButton.clicked.connect(
        lambda: Funcs.getDateTasksInfo(DATA_FILE, dateButton, listWidget)
    )
    buttonGroup.addButton(dateButton)
    if i < today or i > len(startMonth) + len(midMonth):
        dateButton.setEnabled(False)
    grid.addWidget(dateButton, i // 7 + 1, i % 7)

grid.addWidget(listWidget, 7, 0, 3, 7)
grid.addWidget(textEdit, 10, 0, 1, 5)
grid.addWidget(pushButton, 10, 5, 1, 2)
root.resize(400, 400)
root.setLayout(grid)

root.show()

sys.exit(app.exec())