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

    @staticmethod
    def getDateTasksInfo(file: str, dateButton: QPushButton, listWidget: QListWidget) -> list[dict]:
        if not os.path.isfile(file):
            return []

        try:
            tasks_df = pd.read_csv(file, encoding="utf-8").fillna("")
            
            if not tasks_df.empty and "date" in tasks_df.columns:
                target_date = int(dateButton.text())
                article_comments = tasks_df[tasks_df["date"].astype(int) == target_date]

                dictTasks = article_comments.to_dict(orient="records")
                for i in dictTasks:
                    listWidget.addItem(dictTasks[i])
                
        except (pd.errors.EmptyDataError, ValueError):
            pass
        
        return []