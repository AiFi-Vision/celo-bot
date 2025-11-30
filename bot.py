from pyuniswap.pyuniswap import Token
import asyncio
import os
import win32api
import json
import sys
import threading
import time
import calendar;
from datetime import datetime
import math
import requests
from PyQt5 import QtWidgets, QtCore
from PyQt5.QtCore import QObject, QSize, QRect, pyqtSignal, QCoreApplication, QThread, Qt
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import QWidget, QLineEdit, QCheckBox, QPushButton, QLabel, QTextEdit, QComboBox, QRadioButton, QGroupBox
import logging.config

stylesheet1 = """background-color:green
                """
stylesheet2 = """background-color:red
                """
stylesheet3 = """background-color:rgb(13, 13, 13)
                """
stylesheet4 = """color:green
                """
stylesheet5 = """color:red
                """
class Ui_MainWindow(QObject):

    def __init__(self):
        super().__init__()

        self.PROVIDER=''
        self.ADDRESS=''
        self.PRIVATE_KEY=''
        self.liquidity=100
        self.price=1.1
        self.gas_price=6.5
        self.gas_limit=300000
        self.trade_amount=int (0.1 * 10 **18)
        self.BUSD="0xD8763CBa276a3738E6DE85b4b3bF5FDed6D6cA73"
        self.target_address = "0xD8763CBa276a3738E6DE85b4b3bF5FDed6D6cA73"
        self.confirm_flag =True
        self.qtWidget = QtWidgets
        self.MainWindow = QtWidgets.QMainWindow()
        self.MainWindow.show()
        self.setup_ui()
        self.retranslate_ui()
        self.read_config()

########################################### Read Config ###########################################
    def read_config(self):
        try:
            with open('config.json') as f:
                data = json.load(f)
                self.PROVIDER=data["provider"]
                self.ADDRESS=data["address"]
                self.PRIVATE_KEY=data["private_key"]
                self.gas_price=int(float(data["gas_price"])*10**9)
                self.gas_limit= int(data["gas_limit"])
                self.wallet = Token(provider = self.PROVIDER)
                self.wallet.connect_wallet(self.ADDRESS, self.PRIVATE_KEY)  # create token
                self.wallet.set_gaslimit(self.gas_price, self.gas_limit)
                self.show_log(f"wallet connect is  {self.wallet.is_connected()}") # check if the token connected correctly
                f.close()
        except Exception as e:
            self.show_log(f'Config file read failed...!{e}')

########################################### Start button click #######################################
    def start(self):
        self.target_address=self.target_t.text()
        self.liquidity=float(self.liquidity_t.text())* 10**18
        self.price=float(self.price_t.text())
        self.trade_amount=int(float(self.amount_t.text()) * 10**18)
        threading.Thread(target=self.start_bot).start()
    
########################################### Stop button click #######################################
    def stop(self):
        self.confirm_flag=True

########################################### Buy button click #######################################
    def buy_one(self):
        self.target_address=self.target_t.text()
        self.trade_amount=int(float(self.amount_t.text())* 10**18)
        result = self.wallet.buy(token_address=self.target_address, amount=self.trade_amount, timeout=2100)  # buy token as amount
        self.show_log(f"Success bought....{result.hex()}")

######################################## Start Bot ###############################################
    def start_bot(self):
        balance = self.wallet.balance(self.ADDRESS)
        if balance < self.trade_amount:
            self.show_log("Current amount must be  less than trade amount!!!")
            return        
        self.confirm_flag = False
        self.show_log("Success started....")
        while not self.confirm_flag:
            current_price = self.wallet.price(address=self.target_address)/10**18
            lp_address = self.wallet.get_LP('0x471EcE3750Da237f93B8E339c536989b8978a438',self.target_address)
            current_liquidity=self.wallet.balance(lp_address)
            # self.show_log(f"current  Price and liquidity: {current_price} {current_liquidity/10**18}")
            if self.price >= current_price and current_liquidity > self.liquidity:
                threading.Thread(target=self.buy).start()
                time.sleep(10)
            else :
                self.show_log(f"current  Price and liquidity is not best: {current_price} {current_liquidity/10**18}")
            current_balance = self.wallet.balance(self.ADDRESS)
            if (current_balance < balance):
                self.confirm_flag = True
                self.show_log(f"Bought Price: {current_price}")
            time.sleep(1)

######################################## Start Buy ###############################################
    def buy(self):  # address:token address.amount:amount for BNB with wei unit
        buy_flag = False
        while not buy_flag:
            try:
                result = self.wallet.buy(token_address=self.target_address, amount=self.trade_amount, timeout=2100)  # buy token as amount
                buy_flag = True
                self.show_log(f"Success bought....{result.hex()}")
            except Exception as e:
                print(f"Liquidity is not added{e}")
                break 

######################################### Show log ###############################################
    def show_log(self, msg):
        self.log_field_bet.append(f'{msg}')

######################################## UI ######################################################
    def setup_ui(self):
        if self.MainWindow.objectName():
            self.MainWindow.setObjectName(u"MainWindow")
        self.MainWindow.resize(650, 623)
        self.MainWindow.setMinimumSize(QSize(500, 500))
        self.MainWindow.setMaximumSize(QSize(500, 500))
        font = QFont()
        font.setPointSize(10)
        font.setItalic(True)
        self.MainWindow.setFont(font)
        icon = QIcon()
        icon.addFile(u"C:/Users/Enjoy/Downloads/images.png", QSize(), QIcon.Normal, QIcon.Off)
        self.MainWindow.setWindowIcon(icon)
        self.MainWindow.setAutoFillBackground(False)
        self.MainWindow.setStyleSheet(u"background-color:rgb(0, 0, 0);color:white")
        self.central_widget = QWidget(self.MainWindow)
        self.central_widget.setObjectName(u"central_widget")
        font2 = QFont()
        font2.setFamily(u"Avenir Next")
        font2.setPointSize(10)
        font2.setBold(False)
        font2.setItalic(False)
        font2.setUnderline(False)
        font2.setWeight(50)
        font2.setStrikeOut(False)
        font4 = QFont()
        font4.setFamily(u"Arial")
        font4.setPointSize(14)
        font4.setItalic(False)
        font5 = QFont()
        font5.setFamily(u"Yu Gothic UI")
        font5.setPointSize(8)
        font5.setItalic(False)
        font5.setKerning(True)
        
        self.amount_l = QLabel(self.central_widget)
        self.amount_l.setObjectName(u"amount_l")
        self.amount_l.setGeometry(QRect(0, 50, 120, 20))
        self.amount_l.setFont(font2)
        self.amount_l.setAlignment(Qt.AlignCenter)
        self.amount_t = QLineEdit(self.central_widget)
        self.amount_t.setObjectName(u"amount_t")
        self.amount_t.setGeometry(QRect(100, 50, 60, 21))
        self.amount_t.setFont(font5)
        self.amount_t.setStyleSheet(u"border:1px solid white;\n"
                                    "border-radius: 7%;")

        self.target_l = QLabel(self.central_widget)
        self.target_l.setObjectName(u"target_l")
        self.target_l.setGeometry(QRect(0, 20, 120, 20))
        self.target_l.setFont(font2)
        self.target_l.setAlignment(Qt.AlignCenter)
        self.target_t = QLineEdit(self.central_widget)
        self.target_t.setObjectName(u"target_t")
        self.target_t.setGeometry(QRect(100, 20, 300, 21))
        self.target_t.setFont(font5)
        self.target_t.setStyleSheet(u"border:1px solid white;\n"
                                    "border-radius: 7%;")

        self.price_l = QLabel(self.central_widget)
        self.price_l.setObjectName(u"price_l")
        self.price_l.setGeometry(QRect(0, 80, 120, 20))
        self.price_l.setFont(font2)
        self.price_l.setAlignment(Qt.AlignCenter)
        self.price_t = QLineEdit(self.central_widget)
        self.price_t.setObjectName(u"price_t")
        self.price_t.setGeometry(QRect(100, 80, 60, 21))
        self.price_t.setFont(font5)
        self.price_t.setStyleSheet(u"border:1px solid white;\n"
                                    "border-radius: 7%;")

        self.liquidity_l = QLabel(self.central_widget)
        self.liquidity_l.setObjectName(u"liquidity_l")
        self.liquidity_l.setGeometry(QRect(0, 110, 120, 20))
        self.liquidity_l.setFont(font2)
        self.liquidity_l.setAlignment(Qt.AlignCenter)
        self.liquidity_t = QLineEdit(self.central_widget)
        self.liquidity_t.setObjectName(u"liquidity_t")
        self.liquidity_t.setGeometry(QRect(100, 110, 60, 21))
        self.liquidity_t.setFont(font5)
        self.liquidity_t.setStyleSheet(u"border:1px solid white;\n"
                                    "border-radius: 7%;")

        self.log_field_bet = QTextEdit(self.central_widget)
        self.log_field_bet.setObjectName(u"log_field_bet")
        self.log_field_bet.setGeometry(QRect(10, 170, 480, 320))
        self.log_field_bet.setFont(font2)
        self.log_field_bet.setStyleSheet(u"border:1px solid rgb(138, 138, 138);\n"
                                         "border-radius: 7%;")

        self.start_btn = QPushButton(self.central_widget)
        self.start_btn.setObjectName(u"Check")
        self.start_btn.setGeometry(QRect(180, 50, 120, 30))
        self.start_btn.setFont(font4)
        self.start_btn.setStyleSheet(u"border:1px solid rgb(138, 138, 138);\n"
                                         "border-radius: 7%;")
        self.stop_btn = QPushButton(self.central_widget)
        self.stop_btn.setObjectName(u"Check")
        self.stop_btn.setGeometry(QRect(320, 50, 120, 30))
        self.stop_btn.setFont(font4)
        self.stop_btn.setStyleSheet(u"border:1px solid rgb(138, 138, 138);\n"
                                         "border-radius: 7%;")


        self.buy_btn = QPushButton(self.central_widget)
        self.buy_btn.setObjectName(u"Check")
        self.buy_btn.setGeometry(QRect(250, 100, 120, 30))
        self.buy_btn.setFont(font4)
        self.buy_btn.setStyleSheet(u"border:1px solid rgb(138, 138, 138);\n"
                                         "border-radius: 7%;")

        self.MainWindow.setCentralWidget(self.central_widget)

    def retranslate_ui(self):
        self.MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"CELO Trading Bot", None))
        self.amount_l.setText(QCoreApplication.translate("MainWindow", u"Amount", None))
        self.target_l.setText(QCoreApplication.translate("MainWindow", u"Target", None))
        self.price_l.setText(QCoreApplication.translate("MainWindow", u"Price", None))
        self.liquidity_l.setText(QCoreApplication.translate("MainWindow", u"Liquidity", None))
        self.start_btn.setText(QCoreApplication.translate("MainWindow", u"Start", None))
        self.stop_btn.setText(QCoreApplication.translate("MainWindow", u"Stop", None))
        self.buy_btn.setText(QCoreApplication.translate("MainWindow", u"Buy", None))
        self.amount_t.setText("0.1")
        self.price_t.setText("1.5")
        self.liquidity_t.setText("50")
        self.target_t.setText("0xD8763CBa276a3738E6DE85b4b3bF5FDed6D6cA73")
        self.start_btn.clicked.connect(self.start)
        self.stop_btn.clicked.connect(self.stop)
        self.buy_btn.clicked.connect(self.buy_one)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    gui = Ui_MainWindow()
    sys.exit(app.exec_())
