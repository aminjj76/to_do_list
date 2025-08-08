import sys
import sqlite3
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox


class DatabaseManager:
    """Handles all database operations for the to-do list"""
    
    def __init__(self, db_name='mylist.db'):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create table if it doesn't exist"""
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("""CREATE TABLE IF NOT EXISTS todo_list(
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                list_item TEXT NOT NULL,
                                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                )""")
                conn.commit()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
    
    def get_all_items(self):
        """Retrieve all items from the database"""
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT list_item FROM todo_list")
                return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Error retrieving items: {e}")
            return []
    
    def save_items(self, items):
        """Save all items to the database (replaces existing items)"""
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM todo_list")
                for item in items:
                    cursor.execute("INSERT INTO todo_list (list_item) VALUES (?)", (item,))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Error saving items: {e}")
            return False


class TodoListWidget(QtWidgets.QWidget):
    """Main widget containing the to-do list interface"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.db_manager = DatabaseManager()
        self.setup_ui()
        self.connect_signals()
        self.load_items_from_database()
    
    
    def setup_ui(self):
        """Set up the user interface"""
        self.setFixedSize(641, 463)
        
        # Input field
        self.line_edit = QtWidgets.QLineEdit(self)
        self.line_edit.setGeometry(QtCore.QRect(30, 10, 601, 41))
        self.line_edit.setPlaceholderText("Enter a new task...")
        
        # Buttons
        self.add_button = QtWidgets.QPushButton("Add Item", self)
        self.add_button.setGeometry(QtCore.QRect(30, 70, 141, 31))
        
        self.delete_button = QtWidgets.QPushButton("Delete Item", self)
        self.delete_button.setGeometry(QtCore.QRect(180, 70, 141, 31))
        
        self.delete_all_button = QtWidgets.QPushButton("Delete All", self)
        self.delete_all_button.setGeometry(QtCore.QRect(330, 70, 151, 31))
        
        self.save_button = QtWidgets.QPushButton("Save to Database", self)
        self.save_button.setGeometry(QtCore.QRect(490, 70, 141, 31))
        
        # List widget
        self.list_widget = QtWidgets.QListWidget(self)
        self.list_widget.setGeometry(QtCore.QRect(30, 110, 601, 301))
        self.list_widget.setAlternatingRowColors(True)
    
    def connect_signals(self):
        """Connect signals to their respective slots"""
        self.add_button.clicked.connect(self.add_item)
        self.delete_button.clicked.connect(self.delete_item)
        self.delete_all_button.clicked.connect(self.delete_all_items)
        self.save_button.clicked.connect(self.save_to_database)
        self.line_edit.returnPressed.connect(self.add_item)
        
        # Enable delete on double-click
        self.list_widget.itemDoubleClicked.connect(self.delete_item)
    
    def add_item(self):
        """Add a new item to the list"""
        item_text = self.line_edit.text().strip()
        if item_text:
            self.list_widget.addItem(item_text)
            self.line_edit.clear()
            self.line_edit.setFocus()
        else:
            self.show_message("Warning", "Please enter a task!", QMessageBox.Warning)
    
    def delete_item(self):
        """Delete the selected item from the list"""
        current_row = self.list_widget.currentRow()
        if current_row >= 0:
            self.list_widget.takeItem(current_row)
        else:
            self.show_message("Warning", "Please select an item to delete!", QMessageBox.Warning)
    
    def delete_all_items(self):
        """Delete all items from the list after confirmation"""
        if self.list_widget.count() > 0:
            reply = QMessageBox.question(
                self, 
                "Confirm Delete All", 
                "Are you sure you want to delete all items?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.list_widget.clear()
        else:
            self.show_message("Information", "No items to delete!", QMessageBox.Information)
    
    def save_to_database(self):
        """Save all current items to the database"""
        items = []
        for index in range(self.list_widget.count()):
            item = self.list_widget.item(index)
            if item:
                items.append(item.text())
        
        if self.db_manager.save_items(items):
            self.show_message(
                "Success", 
                f"Successfully saved {len(items)} items to database!",
                QMessageBox.Information
            )
        else:
            self.show_message(
                "Error", 
                "Failed to save items to database!",
                QMessageBox.Critical
            )
    
    def load_items_from_database(self):
        """Load all items from the database"""
        items = self.db_manager.get_all_items()
        for item in items:
            self.list_widget.addItem(item)
    
    def show_message(self, title, message, icon=QMessageBox.Information):
        """Show a message box with the given title, message, and icon"""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon)
        msg_box.exec_()


class TodoMainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setup_window()
        self.setup_central_widget()
        self.setup_menu_bar()
        self.setup_status_bar()
 

    
    def setup_window(self):
        """Configure the main window"""
        self.setWindowTitle("To-Do List Application")
        self.setFixedSize(641, 500)
        self.setWindowIcon(self.style().standardIcon(QtWidgets.QStyle.SP_FileDialogDetailedView))
    
    def setup_central_widget(self):
        """Set up the central widget"""
        self.todo_widget = TodoListWidget()
        self.setCentralWidget(self.todo_widget)
    
    def setup_menu_bar(self):
        """Set up the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('File')
        
        save_action = QtWidgets.QAction('Save to Database', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.todo_widget.save_to_database)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        exit_action = QtWidgets.QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Edit menu
        edit_menu = menubar.addMenu('Edit')
        
        add_action = QtWidgets.QAction('Add Item', self)
        add_action.setShortcut('Ctrl+N')
        add_action.triggered.connect(self.todo_widget.add_item)
        edit_menu.addAction(add_action)
        
        delete_action = QtWidgets.QAction('Delete Item', self)
        delete_action.setShortcut('Delete')
        delete_action.triggered.connect(self.todo_widget.delete_item)
        edit_menu.addAction(delete_action)
        
        clear_action = QtWidgets.QAction('Clear All', self)
        clear_action.setShortcut('Ctrl+Shift+D')
        clear_action.triggered.connect(self.todo_widget.delete_all_items)
        edit_menu.addAction(clear_action)
    
    def setup_status_bar(self):
        """Set up the status bar"""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready")
    
    def closeEvent(self, event):
        """Handle the close event"""
        reply = QMessageBox.question(
            self,
            "Confirm Exit",
            "Do you want to save your changes before exiting?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
            QMessageBox.Save
        )
        
        if reply == QMessageBox.Save:
            self.todo_widget.save_to_database()
            event.accept()
        elif reply == QMessageBox.Discard:
            event.accept()
        else:
            event.ignore()


class TodoApplication(QApplication):
    """Main application class"""
    
    def __init__(self, argv):
        super().__init__(argv)

        
        # Set application style
        self.setStyle('Fusion')
        with open('to_do_style.qss.css', 'r') as f:
            self.setStyleSheet(f.read())

        
        # Create and show main window
        self.main_window = TodoMainWindow()
        self.main_window.show()


def main():
    """Main entry point of the application"""
    app = TodoApplication(sys.argv)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())