import os
import pandas as pd
from PyQt6.QtWidgets import QPushButton, QTextEdit, QListWidget, QLineEdit

class Funcs:
    @staticmethod
    def textToWidget(
        inputText: QLineEdit,
        listWidget: QListWidget,
        dateButton: QPushButton
    ):
        text = inputText.text().strip()
        if not dateButton or not text:
            return

        date = dateButton.text()
        row_df = pd.DataFrame({"date": [date], "text": [text]})
        
        row_df.to_csv(
            "data.csv",
            mode='a',
            encoding="utf-8",
            header=not os.path.isfile("data.csv"),
            index=False
        )
        listWidget.addItem(f"{date}: {text}")
        inputText.clear()