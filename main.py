import sys
import math
from time import time as t
import time as tt
import re
import os
import subprocess
import json
from datetime import datetime, timedelta
import webbrowser
import html
import requests
import markdown
from update import get_latest_release, update_available
import pymupdf as fitz

#GUI
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem, QMessageBox, QPushButton, QInputDialog, QFileDialog
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QThread, pyqtSignal, QObject,QTimer,QDate,QProcess,Qt
from qcrelease import Ui_QCRelease
from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDialogButtonBox,
    QMessageBox,
    QTextBrowser,
    QHBoxLayout,
    QTreeWidget,
    QSplitter,
    QTreeWidgetItem
)
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtCore import QUrl, QUrlQuery
from datetime import datetime

#graceful handling
import configparser
import logging
from logging.handlers import RotatingFileHandler

#timed reports
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.use("Agg")


#imports
from Imports.material_data import material_data as raw_material_data
from Imports.material_data import run_report
from Imports.material_data import list_form_to_class_form
from Imports.googleAPI_functions import *
from Imports.pdf_field_annotations import annotate_pdf

#pdf generation
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas
from pypdf import PdfReader, PdfWriter
import pyperclip
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image
)
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from pathlib import Path

APP_VERSION = "1.8.4"
APP_DIR = Path(__file__).resolve().parent
#my_path_to_label_opener = "C:/Program Files/Google/Chrome/Application/chrome.exe"
def create_config():
    config = configparser.ConfigParser()
    # Add sections and key-value pairs
    config['General'] = {
        'initials': 'EH',
        'temp_test_sheet':'temp_test_sheet.pdf',
        'annotated_temp_test_sheet': 'annotated_temp_test_sheet.pdf',
        'path_to_label_opener':'Default',

    }
    config['Google_IDs'] = {
        'RM_check_in_sheet_ID': '1EAEebDpJOGWZIe2bwn-qrQbPUS3r3rAs8tPrc7xFhC0',
        'component_check_in_sheet_ID': '1tYN6ZdOwAArKyEYd9wQ9lMBGtd0YyVgMv_PkTDalw10',
        'label_check_in_sheet_ID':'1IlMSsYDdCt9wU2oM08FMLpykfB7Y6aZzHGDIIj3LufM',
        'FG_log_ID':'1GNJwrCMe61UgUW3gZYEnxh-3ska1MsBgY0vH7bo9Et8',
        'ssf_sheet_ID':'1omkvbp9uCnwgLqeaQ1Bx-09M7o9a09nNtjsFYU9szHQ',
        'rm_test_request_sheet_ID':'1_mhtkm_WtaOGVH5H4-FQYV1_4656AiXUKec8m7KSKy0',
        'testing_log_sheet_ID':'1259PcgexoY4Ufqo3yBjoQTF7p_M230a2AF8O7VspkIQ',
        'google_drive_ID':'0AItqRy9P8sAQUk9PVA',
        'rm_skip_log_ID':'1_mhtkm_WtaOGVH5H4-FQYV1_4656AiXUKec8m7KSKy0',
        'fg_test_request_sheet_ID':'13WDsoTJ5Iwn7ftV-tHEmZNM2yGoSpPnBOieyDLHMQP8',
        'fg_skip_log_ID':'13WDsoTJ5Iwn7ftV-tHEmZNM2yGoSpPnBOieyDLHMQP8'
    }
    # Write the configuration to a file
    with open('config.ini', 'w') as configfile:
        config.write(configfile)

def read_config():
    config = configparser.ConfigParser()

    # Read the configuration file
    try:
        with open(APP_DIR / 'config.ini') as f:
            config.read_file(f)
    except Exception as e:
       logger.error(e)
       logger.error("Creating New config.ini")
       create_config()
       return read_config()
    # Access values from the configuration file
    initials = config.get('General', 'initials')
    RM_check_in_sheet_ID = config.get('Google_IDs', 'RM_check_in_sheet_ID')
    Component_check_in_sheet_ID = config.get('Google_IDs', 'component_check_in_sheet_ID')
    google_drive_ID = config.get('Google_IDs', 'google_drive_ID')
    temp_test_sheet = config.get('General', 'temp_test_sheet')
    annotated_temp_test_sheet = config.get('General', 'annotated_temp_test_sheet')
    path_to_label_opener = config.get('General', 'path_to_label_opener')
    ssf_sheet_ID = config.get('Google_IDs', 'ssf_sheet_ID')
    rm_test_request_sheet_ID = config.get('Google_IDs', 'rm_test_request_sheet_ID')
    testing_log_sheet_ID = config.get('Google_IDs', 'testing_log_sheet_ID')
    label_check_in_sheet_ID = config.get('Google_IDs', 'label_check_in_sheet_ID')
    rm_skip_log_ID = config.get('Google_IDs', 'rm_skip_log_ID')
    FG_log_ID = config.get('Google_IDs', 'FG_log_ID')
    fg_test_request_sheet_ID = config.get('Google_IDs', 'fg_test_request_sheet_ID')
    fg_skip_log_ID = config.get('Google_IDs', 'fg_skip_log_ID')
    # Store retrieved values in a dictionary
    config_values = {
        'initials': initials,
        'RM_check_in_sheet_ID': RM_check_in_sheet_ID,
        'component_check_in_sheet_ID': Component_check_in_sheet_ID,
        'google_drive_ID':google_drive_ID,
        'temp_test_sheet': temp_test_sheet,
        'annotated_temp_test_sheet': annotated_temp_test_sheet,
        'path_to_label_opener': path_to_label_opener,
        'ssf_sheet_ID':ssf_sheet_ID,
        'rm_test_request_sheet_ID':rm_test_request_sheet_ID,
        'testing_log_sheet_ID':testing_log_sheet_ID,
        'label_check_in_sheet_ID':label_check_in_sheet_ID,
        'rm_skip_log_ID':rm_skip_log_ID,
        'FG_log_ID':FG_log_ID,
        'fg_test_request_sheet_ID': fg_test_request_sheet_ID,
        'fg_skip_log_ID':fg_skip_log_ID
    }

    return config_values
def check_for_updates():
    try:
        subprocess.Popen(
            [
                str(APP_DIR / "Python" / "pythonw.exe"),
                str(APP_DIR / "update.py"),
                APP_VERSION,
                str(os.getpid())
            ],
            cwd=str(APP_DIR)
        )

        logger.info("Started update checker")

    except Exception:
        logger.exception("Could not start update checker")
def start_update_install(version, zip_path, temp_dir):
    try:
        logger.info(
            "Starting installation of update %s",
            version
        )

        subprocess.Popen(
            [
                str(APP_DIR / "Python" / "pythonw.exe"),
                str(APP_DIR / "update.py"),
                APP_VERSION,
                "--install",
                str(zip_path),
                str(temp_dir),
                str(os.getpid())
            ],
            cwd=str(APP_DIR)
        )

        logger.info("Update installer process started")

        return True

    except Exception:
        logger.exception(
            "Could not start update installer"
        )

        return False
class search_sheet_worker(QObject):
   progress = pyqtSignal(int)
   complete = pyqtSignal(int,str,str)
   error = pyqtSignal(str)
   configs  = None
   most_recent_request = None
   selected_request = None
   annotate = False




   def find_formula_spreadsheet(self,service, root_folder_id, number):
        FOLDER_MIME = "application/vnd.google-apps.folder"
        SHEET_MIME = "application/vnd.google-apps.spreadsheet"
        number = sanitized_to_int(number)

        if number < 1:
            raise ValueError("Formula number must be positive.")

        # Find the range folder, e.g. 1519 -> Formulas 1501-2000
        range_start = ((number - 1) // 500) * 500 + 1
        range_end = range_start + 499
        range_name = f"Formulas {range_start:04d} - {range_end:04d}"

        def find_child(parent_id, name, mime_type):
            query = (
                f"name = '{name}' "
                f"and mimeType = '{mime_type}' "
                f"and '{parent_id}' in parents "
                "and trashed = false"
            )

            results = service.files().list(
                q=query,
                pageSize=100,
                fields="files(id, name, mimeType)",
                supportsAllDrives=True,
                includeItemsFromAllDrives=True,
            ).execute()

            return results.get("files", [])

        # 1. Find the range folder
        range_folders = find_child(
            root_folder_id, range_name, FOLDER_MIME
        )
        if not range_folders:
            raise FileNotFoundError(f"Range folder not found: {range_name}")

        # 2. Find the folder for the specific number
        number_folders = find_child(
            range_folders[0]["id"], str(number), FOLDER_MIME
        )
        if not number_folders:
            raise FileNotFoundError(f"Formula folder not found: {number}")

        # 3. Find the spreadsheet inside that folder
        spreadsheets = find_child(
            number_folders[0]["id"], "", SHEET_MIME
        )

        # Exact-name lookup above is not appropriate for an unknown spreadsheet
        # name, so search directly by MIME type and parent instead.
        query = (
            f"mimeType = '{SHEET_MIME}' "
            f"and '{number_folders[0]['id']}' in parents "
            "and trashed = false"
        )
        results = service.files().list(
            q=query,
            pageSize=100,
            fields="files(id, name, mimeType)",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()

        spreadsheets = results.get("files", [])
        #print(spreadsheets)
        if not spreadsheets:
            raise FileNotFoundError(
                f"No spreadsheet found in formula folder {number}"
            )

        if len(spreadsheets) > 1:
            raise RuntimeError(
                f"Expected one spreadsheet in folder {number}, "
                f"but found {len(spreadsheets)}."
            )

        spreadsheet = spreadsheets[0]
        url = f"https://docs.google.com/spreadsheets/d/{spreadsheet['id']}/edit"
        webbrowser.open(url)

        return spreadsheet



   def annotate_test_data_sheet(self, given_batch_data):

        if isinstance(given_batch_data, list):

            batch_data = list_form_to_class_form(
                given_batch_data
            )

        else:
            batch_data = given_batch_data

        input_path = "temp_test_sheet.pdf"

        output_path = APP_DIR / "annotated_temp_test_sheet.pdf"

        current_date = todays_date()
        current_time = datetime.now().strftime("%H:%M")

        values = {
            "batch_id": batch_data.batchID,
            "time": current_time,
            "receiving_date": current_date,
            "vendor": batch_data.vendor,
            "vendor_lot": batch_data.vendor_lot_num,
            "expiration_date": batch_data.expiration_date,
            "release_date": current_date
        }

        try:

            fields, placements = annotate_pdf(
                input_path,
                output_path,
                values
            )

            for field, value, x, y, fontsize in placements:

                logger.debug(
                    f"ANNOTATED {field}: {value!r} "
                    f"AT X={x:.2f}, Y={y:.2f}, "
                    f"FONT SIZE={fontsize}"
                )

            if "expiration_date" not in fields:

                logger.info(
                    "PDF DOES NOT CONTAIN AN EXPIRATION DATE "
                    "FIELD. SKIPPING FIELD."
                )

            open_test_data_sheet(
                self.configs["annotated_temp_test_sheet"]
            )

            self.progress.emit(100)

            self.complete.emit(
                1,
                batch_data.ingredientID,
                "FOUND AND ANNOTATED TEST SHEET"
            )

        except Exception:

            logger.exception(
                f"UNABLE TO ANNOTATE TEST SHEET FOR "
                f"{batch_data.ingredientID}"
            )

            return

   def find_test_data_sheet(self):
        found = 0
        if not self.selected_request: requested = self.most_recent_request
        else: requested = self.selected_request
        if not self.selected_request:
           try:
            requested = self.most_recent_request.list_form()
           except Exception as e:
              logger.error(e)
              self.error.emit(str(e))
              self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
        else: requested = self.selected_request
        if requested == None or isinstance(requested,int) or requested[0] in (0,1):
            logger.error("NO BATCH ID PROVIDED")
            self.error.emit("NO BATCH ID PROVIDED")
            self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
            return 0
        ingredientID = requested[1]
        ingredientID = ingredientID.strip()
        self.progress.emit(0)
        creds = None
        
        # The file token.json stores the user's access and refresh tokens, and is
        # created automatically when the authorization flow completes for the first
        # time.
        if os.path.exists(APP_DIR / "drivetoken.json"):
            creds = Credentials.from_authorized_user_file("drivetoken.json", SCOPES)
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
             creds.refresh(Request())
            else:
             flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
             creds = flow.run_local_server(port=0)
            # Save the credentials for the next run
            with open(APP_DIR / "drivetoken.json", "w") as token:
             token.write(creds.to_json())
             self.progress.emit(10)
        try:
         os.remove(self.configs['temp_test_sheet'])
         os.remove(self.configs['annotated_temp_test_sheet'])
        except:
         pass
        self.progress.emit(15)
        try:
            service = build("drive", "v3", credentials=creds)
            page_token = None
            items = []
            # Call the Drive v3 API
            self.progress.emit(20)
            progress = 20
            logger.info("ingredientID:" + ingredientID)
            if self.type_material == 'F' and self.folder_id == "1Iikfd-BISs3jXv74PU8130DSPTI9o_2L":
               mime_type = "application/vnd.google-apps.document"
            elif self.type_material == 'F' and self.folder_id == "1RD9Il2wWnMONohgkbCkQ142sUfkW0zXs":
               mime_type = 'application/vnd.google-apps.spreadsheet'
            else:
               mime_type = "application/pdf"
            #print(mime_type)
            query = (
            f"name contains '{ingredientID}' "
            f"and mimeType = '{mime_type}' "
            "and trashed = false"
            )  

            if self.type_material == 'F':
               folder_id = self.folder_id
               query += f" and '{folder_id}' in parents"
            
            params = {"q":query,
                        "spaces":"drive",
                        "fields":"nextPageToken, files(id, name, mimeType, modifiedTime)",
                        "pageToken":page_token,
                        "includeItemsFromAllDrives":"True",
                        "supportsAllDrives":"True",
                        "orderBy":"modifiedTime desc"
               
            }

            if self.type_material != 'F':
                drive_ID = self.configs['google_drive_ID']
                params["corpora"] = "drive"
                params["driveId"] = drive_ID            
               
            if self.type_material == 'F' and self.folder_id == "1RD9Il2wWnMONohgkbCkQ142sUfkW0zXs":
                try:
                    self.find_formula_spreadsheet(service,self.folder_id,ingredientID[-4:])
                except Exception as e:
                    logger.exception(f"An error occurred: {str(e)}")
                    self.error.emit(str(e))
                    self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
                self.complete.emit(1,ingredientID,"FOUND TEST SHEET")
                self.progress.emit(100)
                return 1           
            while True:
                results = (
                    service.files() #TODO:figure out how to efficiently find the files
                    .list(**params)
                    .execute()
                )
                
                items.append(results.get("files", []))
                page_token = results.get('nextPageToken', None)
                progress += 1
                if progress < 60: self.progress.emit(progress)
                if not page_token:
                    break
                


            for item in items[0]:
                
                progress += 1
                if progress < 90: self.progress.emit(progress)
                if item: #get only populated entries
                    #print(item)
                    
                    if requested[0][1] not in "0123456789": #labels will never match this
                        prefix = f"[{ingredientID[:3]}]"

                        
                        if not item['name'].strip().startswith(prefix):
                            
                            continue
                    elif self.type_material != 'F':
                        pattern = rf"^{re.escape(ingredientID)}(?:\.pdf|\s*-\s*\d+\.pdf)$" #stolen regex hope it works
                        if not re.match(pattern, item['name'], re.IGNORECASE):
                         logger.info("Not an exact match: " + item['name'])
                         continue


                    else:
                       pattern = rf".*{re.escape(ingredientID)}.*"
                       if not re.match(pattern, item['name'], re.IGNORECASE):
                         logger.info("Not an exact match: " + item['name'])
                         continue
                    try:
                # create drive api client
                
                        
                        file_id = item['id']

                        if self.type_material == 'F' and self.folder_id == "1Iikfd-BISs3jXv74PU8130DSPTI9o_2L":
                           url = f"https://docs.google.com/document/d/{file_id}/edit" 
                           webbrowser.open(url)
                           self.complete.emit(1,ingredientID,"FOUND TEST SHEET")
                           self.progress.emit(100)
                           return 1
                        if self.type_material == 'F' and self.folder_id == "1RD9Il2wWnMONohgkbCkQ142sUfkW0zXs":
                           #print("here")
                           self.find_formula_spreadsheet(service,self.folder_id,ingredientID[-4:])
                           self.complete.emit(1,ingredientID,"FOUND TEST SHEET")
                           self.progress.emit(100)
                           return 1                    
                        # pylint: disable=maybe-no-member
                        request = service.files().get_media(fileId=file_id)
                        file = io.BytesIO()
                        downloader = MediaIoBaseDownload(file, request)
                        done = False
                        while done is False:
                            status, done = downloader.next_chunk()
                            logger.info(status)
                            progress += 1
                            if progress < 90: self.progress.emit(progress)
                    
                        file.seek(0)
                        
                        with open(APP_DIR / self.configs['temp_test_sheet'],'wb') as f:
                            shutil.copyfileobj(file, f)
                        found = 1
                        if self.annotate:
                            self.annotate_test_data_sheet(requested)
                            return 1
                        else:
                            open_test_data_sheet(self.configs['temp_test_sheet'])
                            self.progress.emit(100)
                            self.complete.emit(1,ingredientID,"FOUND TEST SHEET")
                            return 1
                            
                    except HttpError as e:
                        logger.error(f"An error occurred: {str(e)}")
                        self.error.emit(str(e)) 
                        self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
                        file = None
                
                    
        except HttpError as e:
            # TODO(developer) - Handle errors from drive API.
            logger.exception(f"An error occurred: {str(e)}")
            self.error.emit(str(e))
            self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
        if not found: 
            self.progress.emit(0)
            self.error.emit("COULD NOT FIND TEST SHEET")
            logger.error("COULD NOT FIND TEST SHEET")
            self.complete.emit(1,"NONE", "FAILED TO FIND TEST SHEET")
            return

from PyQt5.QtCore import QThread, pyqtSignal


class ReportWorker(QThread):

    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(
        self,
        selected_time,
        pivot_date,
        skip_data,
        test_data,
        check_in_data,
        month,
        sheetID,
        overall_sle_data,
        output_path,
        sle_changes,
        report_type = 'R'
    ):
        super().__init__()

        self.selected_time = selected_time
        self.pivot_date = pivot_date
        self.skip_data = skip_data
        self.test_data = test_data
        self.check_in_data = check_in_data
        self.month = month
        self.sheetID = sheetID
        self.overall_sle_data = overall_sle_data
        self.output_path = output_path
        self.sle_changes = sle_changes
        self.report_type = report_type

    def run(self):

        try:

            self.progress.emit(0)

            # -----------------------------
            # CREATE REPORT DATA
            # -----------------------------

            r = timed_report(
                self.selected_time,
                self.pivot_date,
                self.skip_data,
                self.test_data,
                self.sle_changes,
                self.report_type
            )
            r.sheetID = self.sheetID
            self.progress.emit(10)
            #r.get_top_25_sle()
            self.progress.emit(20)
            r.get_incoming(
                self.check_in_data,
                self.month
            )
            if r.selected_time == "ytd":
                months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
                
                month_num = sanitized_to_int(self.pivot_date[0:2])
                for i in range(month_num):
                    month = months[i]
                    year = self.pivot_date[6:10]
                    date_string = month + " " + year
                    month_year = date_string.upper()
                    r.get_incoming(self.check_in_data,
                                    month_year)
            if r.selected_time == "week":
                months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
                
                month_num = sanitized_to_int(self.pivot_date[0:2])

                month = months[month_num-2]
                year = self.pivot_date[6:10]
                #print(self.pivot_date)
                date_string = month + " " + year
                month_year = date_string.upper()
                #print(month_year)
                r.get_incoming(self.check_in_data,
                                month_year)
            self.progress.emit(30)

            r.get_test_log(
                self.sheetID
            )

            self.progress.emit(50)

            r.get_overall_sle(
                self.overall_sle_data
            )

            self.progress.emit(60)

            r.print_values()

            self.progress.emit(70)

            # -----------------------------
            # CREATE PDF
            # -----------------------------

            pdf = PDFReport(
                r,
                self.output_path,
                r.selected_time
                
            )

            pdf.create_pdf()

            self.progress.emit(100)

            self.finished.emit(str(self.output_path))

        except Exception as e:

            logger.exception("Error creating report")

            self.error.emit(str(e))

    def pdf_progress(self, value):

        # PDF is 70-100% of total operation
        overall_progress = 70 + sanitized_to_int(value * 0.30)

        self.progress.emit(overall_progress)     

class labels_thread(QThread):
    result_ready = pyqtSignal(int)
    
    
    def __init__(self):
        super().__init__()
        

    def run(self):
        try:
            label_path = APP_DIR / self.filename
            logger.info("Attempting to open label: %s", label_path)
            logger.info("Label exists: %s", label_path.exists())
            if self.configs["path_to_label_opener"] == "Default":
                os.startfile(str(label_path))
            else:
                subprocess.run(
                    [
                        self.configs["path_to_label_opener"],
                        str(label_path)
                    ],
                    shell=True
                )

        except Exception:
            logger.exception("ERROR IN LABELS THREAD")
class PDFReport:
    selected_time = "week"
    selected_time_ly = "Weekly"

    def time_to_timely(self):
       match (self.selected_time):
          case "day":
             self.selected_time_ly = "Daily"
          case "week":
             self.selected_time_ly = "Weekly"
          case "month":
             self.selected_time_ly = "Monthly"
          case "ytd":
            self.selected_time = "year"
            self.selected_time_ly = "Yearly"
          case _:
             self.selected_time_ly = "N/A"

    def __init__(self, report, output_path,selected_time):
        """
        report      = completed timed_report object
        output_path = location where the PDF should be created
        """
        self.selected_time = selected_time
        self.time_to_timely()
        self.report = report
        self.output_path = Path(output_path)

        # Folder for temporary chart images
        self.chart_folder = self.output_path.parent / "report_charts"
        self.chart_folder.mkdir(exist_ok=True)

        self.styles = getSampleStyleSheet()

        self.title_style = ParagraphStyle(
            "ReportTitle",
            parent=self.styles["Title"],
            fontSize=18,
            leading=22,
            alignment=TA_CENTER,
            spaceAfter=12
        )

        self.section_style = ParagraphStyle(
            "Section",
            parent=self.styles["Heading1"],
            fontSize=14,
            leading=18,
            spaceBefore=10,
            spaceAfter=8
        )

        self.subsection_style = ParagraphStyle(
            "Subsection",
            parent=self.styles["Heading2"],
            fontSize=11,
            leading=14,
            spaceBefore=8,
            spaceAfter=5
        )

        self.normal_style = ParagraphStyle(
            "NormalReport",
            parent=self.styles["Normal"],
            fontSize=9,
            leading=12
        )

        self.story = []

    # ---------------------------------------------------------
    # MAIN PDF CREATION
    # ---------------------------------------------------------

    def create_pdf(self):
        """
        Creates the complete PDF report.
        """

        doc = SimpleDocTemplate(
            str(self.output_path),
            pagesize=letter,
            rightMargin=0.55 * inch,
            leftMargin=0.55 * inch,
            topMargin=0.55 * inch,
            bottomMargin=0.55 * inch
        )

        self.story = []

        self.add_summary_page()
        self.story.append(PageBreak())
        try:
            self.add_skip_progress_page()
            #self.story.append(PageBreak())
        except Exception as e:
           logger.exception(e)

        self.add_sle_changes_page()
        self.story.append(PageBreak())

        self.add_top_25_page()

        doc.build(
            self.story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number
        )

        self.cleanup_charts()

        return str(self.output_path)

    # ---------------------------------------------------------
    # PAGE NUMBER
    # ---------------------------------------------------------

    def add_page_number(self, canvas, doc):
        canvas.saveState()

        canvas.setFont("Helvetica", 8)

        canvas.drawRightString(
            letter[0] - 0.55 * inch,
            0.3 * inch,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # ---------------------------------------------------------
    # PAGE 1
    # ---------------------------------------------------------

    def add_summary_page(self):

        start_date, end_date = self.get_report_dates()

        self.story.append(
            Paragraph(
                f"RM QC Report for the {self.selected_time} of {start_date}",
                self.title_style
            )
        )

        self.story.append(Spacer(1, 0.15 * inch))

        self.story.append(
            Paragraph(
                f"{self.selected_time_ly} Summary",
                self.section_style
            )
        )

        incoming = len(self.report.incoming['values'])
        duplicates = len(self.report.duplicate_lots)
        skips = len(self.report.sle_skips)

        tested = incoming - duplicates - skips
        self.report.read_prev_total_cost()
        self.report.write_total_cost()
        summary_data = [
            ["Metric", "Value"],
            ["Incoming ingredients", str(incoming)],
            ["Duplicates", str(duplicates)],
            ["SLE skips", str(skips)],
            ["Tested", str(tested)],
                        [
                "Previous week cost estimate",
                f"${self.report.prev_week_cost:,.2f}"
            ],
            [
                "Estimated total cost of tests",
                f"${self.report.total_cost:,.2f}"
            ]
        ]

        self.story.append(
            self.make_table(
                summary_data,
                widths=[4.5 * inch, 2.0 * inch]
            )
        )

        self.story.append(Spacer(1, 0.25 * inch))

        self.story.append(
            Paragraph(
                "Testing Breakdown",
                self.section_style
            )
        )

        chart_path = self.create_testing_pie_chart(
            tested,
            skips,
            duplicates
        )

        self.story.append(
            Image(
                str(chart_path),
                width=5.0 * inch,
                height=3.5 * inch
            )
        )

    # ---------------------------------------------------------
    # PAGE 2
    # ---------------------------------------------------------

    def add_skip_progress_page(self):

        self.story.append(
            Paragraph(
                "Skip Lot Progress",
                self.title_style
            )
        )

        self.story.append(
            Paragraph(
                "SLE Status of Ingredients Received During the Reporting Period",
                self.section_style
            )
        )

        # ---------------------------------------------
        # SLE PIE CHARTS
        # ---------------------------------------------

        weekly_chart = self.create_sle_pie_chart(
            self.report.sle_graph_values,
            self.report.sle_graph_labels,
            f"{self.selected_time_ly} SLE Status"
        )

        overall_chart = self.create_sle_pie_chart(
            self.report.overall_sle_values,
            self.report.sle_graph_labels,
            "Overall SLE Status"
        )

        # Create smaller images so both fit on the same page
        weekly_image = Image(
            str(weekly_chart),
            width=3.1 * inch,
            height=2.3 * inch
        )

        overall_image = Image(
            str(overall_chart),
            width=3.1 * inch,
            height=2.3 * inch
        )

        # Put both charts side-by-side
        chart_table = Table(
            [
                [
                    Paragraph(
                        f"{self.selected_time_ly} SLE Distribution",
                        self.subsection_style
                    ),
                    Paragraph(
                        "Overall SLE Status",
                        self.subsection_style
                    )
                ],
                [
                    weekly_image,
                    overall_image
                ]
            ],
            colWidths=[3.25 * inch, 3.25 * inch]
        )

        chart_table.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),

                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ])
        )

        self.story.append(chart_table)

    # ---------------------------------------------------------
    # PAGE 3
    # ---------------------------------------------------------

    def add_sle_changes_page(self):

        self.story.append(
            Paragraph(
                "SLE Status Changes",
                self.title_style
            )
        )

        self.story.append(
            Paragraph(
                "SLE Status Changes During the Reporting Period",
                self.section_style
            )
        )

        if not self.report.sle_changes:

            self.story.append(
                Paragraph(
                    "No SLE status changes were recorded during this reporting period.",
                    self.normal_style
                )
            )

            return

        table_data = [
            [
                "Ingredient",
                "Vendor",
                "Previous SLE",
                "New SLE"
            ]
        ]

        for key, change in self.report.sle_changes.items():

            # Key is:
            # "INGREDIENT VENDOR"

            parts = key.split(" ", 1)

            ingredient = parts[0]
            vendor = parts[1] if len(parts) > 1 else ""

            table_data.append([
                ingredient,
                vendor,
                str(change.get("old", "")),
                str(change.get("new", ""))
            ])

        self.story.append(
            self.make_table(
                table_data,
                widths=[
                    1.5 * inch,
                    2.5 * inch,
                    1.0 * inch,
                    1.0 * inch
                ]
            )
        )

    # ---------------------------------------------------------
    # PAGE 4
    # ---------------------------------------------------------

    def add_top_25_page(self):
        if self.report.report_type == 'F':
           return
        self.story.append(
            Paragraph(
                "Top 25 Ingredients",
                self.title_style
            )
        )

        self.story.append(
            Paragraph(
                "Lots Received and SLE Status",
                self.section_style
            )
        )

        table_data = [
            [
                "Ingredient",
                "Lots Received",
                "SLE Status"
            ]
        ]

        for ingredient in self.report.top_25_ingredients:

            data = self.report.top_25_data.get(
                ingredient,
                []
            )

            lot_count = len(data) - 1

            # Get the SLE status from the stored data.
            # Your current format is:
            # [batchID, "SLE STATUS: X"]

            sle_statuses = []

            for entry in data:

                if len(entry) >= 2:

                    status = str(entry[1])

                    if "SLE STATUS:" in status:
                        status = status.replace(
                            "SLE STATUS:",
                            ""
                        ).strip()

                        sle_statuses.append(status)

            if sle_statuses:

                # Display the most recently encountered status.
                sle_status = sle_statuses[-1]

            else:
                sle_status = "N/A"

            table_data.append([
                ingredient,
                str(lot_count),
                sle_status
            ])

        self.story.append(
            self.make_table(
                table_data,
                widths=[
                    3.0 * inch,
                    1.5 * inch,
                    1.5 * inch
                ]
            )
        )
# ---------------------------------------------------------
# CHARTS
# ---------------------------------------------------------

    def create_testing_pie_chart(self, tested, skips, duplicates):

        values = [tested, skips, duplicates]
        logger.info(f"ACTUAL PIE VALUES: {values}")
        labels = ["Tested", "SLE Skips", "Duplicates"]

        total = sum(values)

        legend_labels = [
            f"{label} ({value / total * 100:.1f}%)" if total else f"{label} (0.0%)"
            for label, value in zip(labels, values)
        ]

        path = self.chart_folder / "testing_breakdown.png"

        fig, ax = plt.subplots(figsize=(6.5, 5))

        wedges, _ = ax.pie(
            values,
            startangle=90,
            counterclock=False,
            colors=[
                "#4C78A8",  # muted blue
                "#F2B134",  # muted amber
                "#D95F59"   # muted red
            ],
            wedgeprops={
                "linewidth": 1.5,
                "edgecolor": "white"
            }
        )

        ax.legend(
            wedges,
            legend_labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.08),
            ncol=3,
            frameon=False
        )

        ax.set_title(
            "Testing Requests",
            fontsize=14,
            fontweight="bold",
            pad=15
        )

        ax.axis("equal")

        fig.tight_layout()
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)

        return path


    def create_sle_pie_chart(self, values, labels, title):

        total = sum(values)

        legend_labels = [
            f"{label} ({value / total * 100:.1f}%)" if total else f"{label} (0.0%)"
            for label, value in zip(labels, values)
        ]

        path_name = title.lower().replace(" ", "_")
        path = self.chart_folder / f"{path_name}.png"

        fig, ax = plt.subplots(figsize=(6.5, 5))

        wedges, _ = ax.pie(
            values,
            startangle=90,
            counterclock=False,
            colors=[
                "#264653",
                "#2A9D8F",
                "#52B788",
                "#8AB17D",
                "#E9C46A",
                "#F4A261"
            ],
            wedgeprops={
                "linewidth": 1.5,
                "edgecolor": "white"
            }
        )

        ax.legend(
            wedges,
            legend_labels,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.08),
            ncol=3,
            frameon=False
        )

        ax.set_title(
            title,
            fontsize=14,
            fontweight="bold",
            pad=15
        )

        ax.axis("equal")

        fig.tight_layout()
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)

        return path

    # ---------------------------------------------------------
    # TABLE CREATOR
    # ---------------------------------------------------------

    def make_table(self, data, widths=None):

        table = Table(
            data,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(
            TableStyle([
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.black
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),

                (
                    "FONTNAME",
                    (0, 1),
                    (-1, -1),
                    "Helvetica"
                ),

                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),

                (
                    "ALIGN",
                    (1, 1),
                    (-1, -1),
                    "CENTER"
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                )
            ])
        )

        return table

    # ---------------------------------------------------------
    # DATE
    # ---------------------------------------------------------

    def get_report_dates(self):

        # Your pivot_date is already the date used by
        # timed_report. For a weekly report, calculate
        # Monday through Sunday.

        try:

            from datetime import datetime, timedelta

            date = datetime.strptime(
                self.report.pivot_date,
                "%m/%d/%Y"
            )

            monday = date - timedelta(
                days=date.weekday()
            )

            sunday = monday + timedelta(days=6)

            return (
                monday.strftime("%m/%d/%y"),
                sunday.strftime("%m/%d/%y")
            )

        except Exception:

            return (
                str(self.report.pivot_date),
                str(self.report.pivot_date)
            )

    # ---------------------------------------------------------
    # CLEANUP
    # ---------------------------------------------------------

    def cleanup_charts(self):

        if not self.chart_folder.exists():
            return

        for file in self.chart_folder.iterdir():

            try:
                file.unlink()
            except Exception:
                pass

        try:
            self.chart_folder.rmdir()
        except Exception:
            pass
class timed_report():
       available_times = ["day","week","month","ytd"] #how long the report will cover. ytd = year-to-date
       selected_time = ""
       pivot_date = ""
 #should always equal unrecieved + released - give or take a little
       unrecieved = [] 
       released = []
       duplicate_lots = []
       sle_skips = []
       total_cost = 0
       percent_skipped = 0 #len(duplicate_lots) + len(sle_skips) / len(released)
       percent_duplicates = 0 
       percent_sle_skipped = 0
       
       percent_at_sle_x = []
       skip_data = []
       sle_values = []
       sle0 = []
       sle1 = []
       sle2 = []
       sle3 = []
       sle4 = []
       sle5 = []
       sle0_5 = []
       test_log = []
       tests_requested_within_timeframe = []
       test_data = []
       incoming_ingredients = set()
       
       #report variables
       sle_graph_labels = ["SLE0", "SLE1","SLE2","SLE3","SLE4","SLE5"]
       sle_graph_values = []
       skipped_graph_labels = ["Tested","SLE Skips","Duplicates"]
       skipped_graph_values = []
       overall_sle_values = []

       #important ingredient codes
       top_25_ingredients = ['BRP000U','CPB000U','BRF000P','MRG000P','MCC102P','AML000P','OLE020S','ECH004S','RBR000P','POM000P','GQD000P','JCI-160','BRP000U','BBG097S','AAC000P','DLF041C','OFE101C','BDR000P','MGS000P','DCP023S','RSV098S','GMO060S','LEU000P','THE000P','MGG040S']
       top_25_data = {}
       top_25_sle = {}

       def write_total_cost(self):
          filename = "rm_prev_cost_estimate.txt" if self.report_type == 'R' else "fg_prev_cost_estimate.txt"
          with open(APP_DIR / filename,'w') as file:
             file.write(str(self.total_cost))
       def read_prev_total_cost(self):
          try:
            filename = "rm_prev_cost_estimate.txt" if self.report_type == 'R' else "fg_prev_cost_estimate.txt"
            with open(APP_DIR / filename,'r') as file:
                self.prev_week_cost = sanitized_to_int(file.read())
          except:
             logger.exception("Error in reading previous week cost")
             self.prev_week_cost = 0 

       def sle_pie_chart(self,sle_values):
          plt.pie(sle_values,labels=self.sle_graph_labels)
          plt.title("SLE STATUS")
          

       def skipped_pie_chart(self,skipped_graph_values):
          plt.pie(self.skipped_graph_values,labels=self.skipped_graph_labels)
          plt.title("TESTING REQUESTS")
          

       def __init__(self,selected_time,pivot_date,skip_data,test_data,sle_changes,report_type = 'R'):
        logger.info(f"--Report initiated for {selected_time}--")
        
        if self.valid_selected_time(selected_time):
           
           self.selected_time = selected_time
        else:
           
           self.selected_time = "week"
        self.pivot_date = pivot_date
        self.skip_data = skip_data
        self.test_data = test_data
        self.sle_changes = sle_changes
        for ingredient in self.top_25_ingredients:
           self.top_25_data[ingredient] = []

        self.report_type = report_type
        self.unrecieved = []
        self.released = []
        self.duplicate_lots = []
        self.sle_skips = []

        self.percent_at_sle_x = []

        self.sle_values = []

        self.sle0 = []
        self.sle1 = []
        self.sle2 = []
        self.sle3 = []
        self.sle4 = []
        self.sle5 = []
        self.sle0_5 = []

        self.test_log = []
        self.tests_requested_within_timeframe = []

        self.incoming_ingredients = set()

        self.sle_graph_values = []
        self.skipped_graph_values = []
        self.overall_sle_values = []

        self.total_cost = 0
        self.prev_week_cost = 0
        self.get_top_25_sle()

       def valid_selected_time(self,selected_time):
          if selected_time in self.available_times:
             logger.info("Selected time valid")
             return True
          else:
            logger.warning("Selected time invalid")
            return False

       def check_valid_date(self,indate):
        try:
          date = convert_between_date_formats(strip_date_zeros(indate))
          zeroless_pivot_date = convert_between_date_formats(strip_date_zeros(self.pivot_date))
          date_range = self.selected_time

          match (date_range):
            case "day":
                if zeroless_pivot_date == date:
                   return True
                else:
                   return False
            case "week":
                dt = datetime.strptime(zeroless_pivot_date,"%m/%d/%Y")
                week = [
                     convert_between_date_formats(strip_date_zeros((dt - timedelta(days=dt.weekday()) + timedelta(days=i)).strftime("%m/%d/%Y")))
                     for i in range(7)
                                    ]
                
                if date in week:
                   
                   return True
                else:
                   return False
                
            case "month":
                try:
                    pivot_month = datetime.strptime(
                        zeroless_pivot_date,
                        "%m/%d/%Y"
                    ).month

                    date_month = datetime.strptime(
                        date,
                        "%m/%d/%Y"
                    ).month

                    return pivot_month == date_month

                except:
                    logger.exception("Invalid date")
                    return False

            case "ytd":
                try:

                    if zeroless_pivot_date[-2:] == date[-2:]:

                     return True
                    else:
                     return False
                except:
                    logger.exception("Invalid date")
                    return False
            case _:
                return False
        except:
           logger.error("Error in check_valid_date")
           return True


       def search_test_data(self,batchID,ingredientID,vendor):
              test_data = 0
              try:
               i = 0
               for entry in self.test_data:
                   if entry[0] == ingredientID:
                       test_data = entry
                       rownum = i
                       break  
                   i += 1
              except Exception as e:
                 logger.error(e)
              if test_data == 0:
                 logger.info("COULD NOT FIND TEST DATA IN CACHE. RECACHING...")
                 #self.cache_test_data(self.sheetID)
                 
                
              i = 0
              for entry in self.test_data:
                            try:  
          
                             if entry[0] == ingredientID:
       
                                 test_data = entry
                                 rownum = i
                                 
                                 break  
                            
                            except Exception as e:
                             logger.error(e)
                            i += 1
              if test_data == 0:
                 logger.error("COULD NOT FIND TEST DATA")
                 return 0
              else:
                 skip_value = self.get_skipped(ingredientID,vendor,batchID)
                 try:
                   if entry[7] == "PENDING" or entry[7] == None:
                     price = 0
                   else: price = entry[7]

                 except Exception as e:
                    logger.exception(e)
                    price = 0
                 
                 data = td(ingredientID=entry[0],ingredient_name=entry[1],heavy_metals=yes_no_to_bool(entry[2]),routine_micros=yes_no_to_bool(entry[3]),standard_request=entry[4],request_method = entry[5],request_specs = entry[6],standard_price=price,skip=skip_value)
                 
                 self.total_cost += sanitized_to_int(data.standard_price)
                 
                 return data
       
       def get_sle_status(self,ingredientID,vendor,skip_data):
            for entry in skip_data:
             if len(entry) < 4:
              continue
             try:
                 if entry[2].strip() == ingredientID.strip() and entry[3].strip() == vendor.strip():

                    return sanitized_to_int(entry[0])
             except IndexError:
                pass
                
       def seperate_by_sle_status(self):
          for entry in self.sle_values:
             match entry[3]:
                case 0:
                   self.sle0.append(entry)
                case 1:
                   self.sle1.append(entry)
                case 2:
                   self.sle2.append(entry)
                case 3:
                   self.sle3.append(entry)
                case 4:
                   self.sle4.append(entry)
                case 5:
                   self.sle5.append(entry)
                case _:
                   logger.info("Failed to assign entry")
          self.sle0_5.append(self.sle0)
          self.sle0_5.append(self.sle1)
          self.sle0_5.append(self.sle2)
          self.sle0_5.append(self.sle3)
          self.sle0_5.append(self.sle4)
          self.sle0_5.append(self.sle5)
                    
       def get_incoming(self,check_in_data,month,recursive_depth = 0):

          new_values = []
          index = month
          if self.report_type == 'R' and " " in month[-4:]:
             length = len(month)
             first_part = month[0:length-2]
             second_part = month[-2:]
             index = first_part + "20" + second_part

          if self.report_type == 'F' and recursive_depth == 0: #recurse to pull all probably ifefficient as hell
             self.get_incoming(check_in_data, month,1)
             index = 'PROD First Shift 2026'
          if self.report_type == 'F' and recursive_depth == 1:
             self.get_incoming(check_in_data,month,2)
             index = 'PROD Second Shift 2026'
          if self.report_type == 'F' and recursive_depth == 2:
             index = 'PROD Powders 2026'             
          for row in check_in_data[index]['values']:
                if not row or not str(row[0]).strip():
                    continue

                # YTD already gets the correct months from test_report()
                if self.selected_time == "ytd":
                    new_values.append(row)
                    continue

                # Other report types need date filtering
                try:
                    if self.report_type == 'R' and self.check_valid_date(row[13]):
                        new_values.append(row)
                    elif self.report_type == 'F' and self.check_valid_date(row[0]):
                        new_values.append(row)
                except IndexError:
                    # No date available, so add without date checking
                    new_values.append(row)
          if not hasattr(self, 'incoming'):
            self.incoming = {'values': []}
            logger.info(
                f"GET_INCOMING START: {month} | "
                f"current total = {len(self.incoming['values']) if hasattr(self, 'incoming') else 0}")
         
          logger.info(f"{month}: adding {len(new_values)} entries")
          self.incoming['values'].extend(new_values)
          logger.info(f"{month}: total is now {len(self.incoming['values'])}")
          logger.info("Got Incoming")
          logger.info(f"YTD total after {month}: {len(self.incoming['values'])}")
          for entry in new_values:   
             check_skip = True

             try:
                self.incoming_ingredients.add(entry[1])
             except:
                logger.exception("Failed to add ingredient")
             try:
                if  self.report_type == 'R' and yes_no_to_bool(entry[20]):
                    self.duplicate_lots.append(entry)
                    check_skip = False
             except IndexError:
                 logger.exception("Index Error")
             try:
                if self.report_type == 'F' and yes_no_to_bool(entry[8]):
                    self.duplicate_lots.append(entry)
                    check_skip = False
             except IndexError:
                 logger.exception("Index Error")
             try:
                if not entry[16].strip():
                    self.unrecieved.append(entry)
             except IndexError:
                logger.exception("Index Error")
             try:
                if entry[17].strip():
                    self.released.append(entry)
             except IndexError:
                logger.exception("Index Error")
             if self.report_type == 'R':
                try:
                    sle = self.get_sle_status(entry[1],entry[3],self.skip_data)
                    self.sle_values.append([entry[0],entry[1],entry[3],sle])
                except:
                    logger.exception("Error in sle values")
             elif self.report_type == 'F':
                try:
                    sle = self.get_sle_status(entry[1][-4:],entry[1][-4:],self.skip_data)
                    self.sle_values.append([entry[0],entry[1][-4:],entry[1][-4:],sle])
                except:
                    logger.exception("Error in sle values")
             try:
                #print(f"Calling get_skipped on {entry[0]} {entry[1]}")
                if check_skip and self.report_type == 'R' and self.get_skipped(entry[1],entry[3],entry[0]):
                        if entry not in self.sle_skips:
                            self.sle_skips.append(entry)
                elif check_skip and self.report_type == 'F' and self.get_skipped(entry[1][-4:],entry[1][-4:],entry[5][-7:]):
                        if entry not in self.sle_skips:
                            self.sle_skips.append(entry)
             

             except:
                logger.exception("Error in get_skipped")
             try:
                if entry[1] in self.top_25_ingredients:
                       self.top_25_data[entry[1]].insert(
                        0,
                        [entry[0], f"SLE STATUS: {sle}"]
                    )
             except:
                logger.exception("Error in checking top 25 status")
                
          #print(len(self.duplicate_lots))
          
          self.percent_duplicates = len(self.duplicate_lots)/len(self.incoming['values']) * 100

       
       def get_skipped(self,ingredientID,vendor,batchID):
              #return False #fix skip value check
              skip = "Not Found"
              
              column = None
              #print(f"Checking {vendor} {ingredientID}")

              for entry in self.skip_data:
                 
                 try: 
                    if len(entry) < 4:
                        continue  
                    
                    if self.report_type == 'R' and entry[2] == ingredientID and entry[3] == vendor:
                       i = 0
                       for id in entry:
                          
                          if id == batchID:
                           column = i
                           break
                          i += 1  
                
                    if self.report_type == 'F' and entry[2] == ingredientID and entry[3] == vendor:
                       i = 0
                       for id in entry:
                          
                          if id == batchID:
                           column = i
                           break
                          i += 1  
                 except Exception as e:
                  logger.error(e)
                 

              try:
               skip = skip_value_by_column(column)
              except Exception as e:
               logger.error(e)
               logger.error("COULD NOT FIND SKIP DATA")
               return 0
              if str(skip) == "Not Found":
                 logger.error("COULD NOT FIND SKIP DATA")
                 return 0
              else: return skip

       def get_top_25_sle(self):
        if self.report_type == 'R':
           file = APP_DIR / "rm_sles.json"
        elif self.report_type == 'F':
           file = APP_DIR / "fg_sles.json"
           return
        else: return
        with open(file, "r") as f:
            self.top_25_sle_data = json.load(f)


        for ingredient in self.top_25_ingredients:

            sle = "N/A"
            
            try:

                ingredient_id = ingredient.strip().upper()

                sle_values = []


                for key, value in self.top_25_sle_data.items():

                    key = key.replace("\r", "").replace("\n", "").strip().upper()

                    # Get ingredient ID from beginning of key
                    key_ingredient = key.split()


                    if key_ingredient and key_ingredient[0] == ingredient_id:

                        sle_values.append(int(value))
                if sle_values:
                    sle = max(sle_values)


                self.top_25_data[ingredient] = [
                    ["", f"SLE STATUS: {sle}"]
                ]

            except Exception:
                logger.exception("Error getting SLE status")
       
       def get_test_log(self,sheetID):
          try:
            self.test_log = cache_test_log(sheetID)['values']
          except Exception as e:
             logger.exception(e)
             return
          for entry in self.test_log:
            try:
             if len(entry) < 8:
                continue
             
             if self.check_valid_date(entry[5]): #TODO: update to work within specified range
                
                self.tests_requested_within_timeframe.append(self.search_test_data(entry[0],entry[1],entry[2]))
            except:
               logger.exception("Error in get_test_log")
       
       def get_overall_sle(self,overall_data):
          data = overall_data
          
          for i in range(6):
             self.overall_sle_values.append(float([data[i][2]][0]))

       def print_values(self):
          self.seperate_by_sle_status()
          
          sle_values = []
          sle_graph_values = []
          self.percent_sle_skipped = (round(len(self.sle_skips)/len(self.incoming['values'])*100,2))
          self.percent_skipped = ((len(self.sle_skips)+len(self.duplicate_lots))/len(self.incoming['values'])*100)
          total_sle = sum(len(group) for group in self.sle0_5)
          for i in range(6):
             #print(self.sle0_5)
             try:
                self.sle_graph_values.append(len(self.sle0_5[i]))
                self.percent_at_sle_x.append(round(len(self.sle0_5[i])/total_sle*100,2)) #TODO: account for duplicate ingredients
             except Exception as e:
                logger.exception(e)

         

          logger.info("SELECTED TIME")
          logger.info(self.selected_time)
          logger.info("PERCENT DUPLICATES")
          logger.info(f"{round(self.percent_duplicates,2)}%")
          logger.info("PERCENT SLE SKIPS")
          logger.info(f"{round(self.percent_sle_skipped,2)}%")
          logger.info("PERCENT SKIPPED LOTS")
          logger.info(f"{round(self.percent_skipped,2)}%")
          logger.info(f"#Duplicates: {len(self.duplicate_lots)}")
          logger.info(f"#SLE Skips: {len(self.sle_skips)}")
          logger.info(f"#Total: {len(self.incoming['values'])}")
          logger.info(f"Total Estimated Cost Of Tests: {self.total_cost}")
          try:
            logger.info(f"PERCENT SLE 0: {self.percent_at_sle_x[0]}%, 1: {self.percent_at_sle_x[1]}%, 2: {self.percent_at_sle_x[2]}%, 3: {self.percent_at_sle_x[3]}%, 4: {self.percent_at_sle_x[4]}%, 5: {self.percent_at_sle_x[5]}%,")
          except Exception as e:
             logger.exception(e)
          logger.info("TOP 25 INGREDIENTS RECEIVED")
          logger.info(self.top_25_data)
          logger.info("INCOMING INGREDIENTS")
          logger.info(self.incoming_ingredients)
          logger.info("OVERALL SLE")
          logger.info(self.overall_sle_values)
          try:
            self.sle_pie_chart(self.sle_graph_values)
            self.sle_pie_chart(self.overall_sle_values)
          except Exception as e:
             logger.exception(e)
          self.skipped_graph_values = []
          tested = len(self.incoming['values']) - len(self.duplicate_lots) - len(self.sle_skips)
          logger.info(f"Incoming: {len(self.incoming['values'])}")
          logger.info(f"Duplicates: {len(self.duplicate_lots)}")
          logger.info(f"SLE skips: {len(self.sle_skips)}")
          logger.info(f"Tested: {tested}")
          self.skipped_graph_values.append(tested)
          self.skipped_graph_values.append(len(self.sle_skips))
          self.skipped_graph_values.append(len(self.duplicate_lots))
          try:
            self.skipped_pie_chart(self.skipped_graph_values)
          except Exception as e:
             logger.exception(e)
class MyApp(QMainWindow, Ui_QCRelease):

    most_recent_request = None
    selected_request = 0  
    cached_RM_check_in_values = {}
    cached_component_check_in_values = {}
    cached_label_check_in_values = {}
    cached_FG_log_values = {}
    cached_test_values = []
    cached_skip_values = []
    recent_requests = []
    to_be_tested = []
    annotate = False
    timestamp = False
    configs = {}
    label_request_date = str(todays_date())
    rm_fg = True
    labels_checked = False
    config_regenerated = False

    #run report variables
    starttime = 0
    endtime = 0
    batches_released = []
    labels_created = []
    batches_searched = []
    test_sheets_searched = []
    tests_requested = []
    total_price_of_tests = 0
    heavy_metals_price = 114
    routine_micros_price = 55

    #timed report variables
    selected_date_range = "week"
    pivot_date = str(todays_date())

    changes = {}
    def __init__(self):
        super().__init__()
        self.starttime = t()
        # Set up the UI generated by Qt Designer
        self.setupUi(self)
        self.progressBar.setValue(0)
        self.testsheetprogressbar.setValue(0)
        self.tustinbar.setValue(0)
        
        # Connect GUI
        self.displaydatabutton.clicked.connect(self.display_clicked) #connect display data button
        self.annotatesheetbox.stateChanged.connect(self.annotate_state_change)
        self.searchtestsheetbutton.clicked.connect(self.search_sheet_clicked)
        self.createlabelsbutton.clicked.connect(self.create_labels_clicked)
        self.timestampbox.stateChanged.connect(self.timestamp_state_change)
        self.batchdatatable.cellClicked.connect(self.get_selected_cell_batch_data)
        self.testingtable.cellClicked.connect(self.get_selected_cell_batch_data)
        self.releaseButton.clicked.connect(self.release_clicked)
        self.batchIDinput.returnPressed.connect(self.release_clicked)
        self.tustinbutton.clicked.connect(self.tustinbuttonclicked)
        self.actionOpen.triggered.connect(self.open_clicked)
        self.actionSave.triggered.connect(lambda: self.create_save_file("qc_release_save_" + tt.strftime("%Y%m%d-%H%M%S") + ".json"))
        self.actionSave_As.triggered.connect(self.save_as_clicked)
        self.actionRefresh_Check_In_Data.triggered.connect(self.cache_rm_clicked)
        self.actionRefresh_Component_Check_In_Data.triggered.connect(self.cache_comp_clicked)
        self.actionRefresh_Label_Check_In_Data.triggered.connect(self.cache_label_clicked)
        self.actionRefresh_Test_and_Skip_Data.triggered.connect(self.cache_test_clicked)
        self.actionEdit_Config.triggered.connect(self.edit_config_clicked)
        self.actionAbout.triggered.connect(self.show_about)
        self.actionReport_a_Problem.triggered.connect(self.report_issue)
        self.actionRelease_Notes.triggered.connect(self.show_release_notes)
        self.actionCheck_for_Updates.triggered.connect(self.check_for_updates)
        self.actionUser_Guide.triggered.connect(self.show_user_guide)
        self.report_test_button.clicked.connect(self.test_report)
        self.dayButton.toggled.connect(lambda:self.update_selected_range("day"))
        self.weekButton.toggled.connect(lambda:self.update_selected_range("week"))
        self.monthButton.toggled.connect(lambda:self.update_selected_range("month"))
        self.yearButton.toggled.connect(lambda:self.update_selected_range("ytd"))
        self.report_date.setDate(QDate.currentDate())
        self.report_date.userDateChanged.connect(self.update_pivot_date)
        self.labels_date_edit.setDate(QDate.currentDate())
        self.labels_date_edit.userDateChanged.connect(self.update_labels_date)
        self.report_progress_bar.setValue(0)
        self.labelsthread = labels_thread()
        self.rm_button.toggled.connect(lambda: self.select_rm_fg('R'))
        self.fg_button.toggled.connect(lambda: self.select_rm_fg('F'))
        self.labels_button.toggled.connect(lambda: self.select_rm_fg('L'))
        self.rm_button.setChecked(True)
        self.weekButton.setChecked(True)

    def update_labels_date(self):
       value = self.labels_date_edit.date()
       self.label_request_date = value.toString("MM/dd/yy")
       logger.info(self.label_request_date)
       
       return
      
    def select_rm_fg(self,rm): #rm is true fg is false
       match rm:
            case 'R':
               self.rm_fg = True
               self.labels_checked = False
            case 'F':
               self.rm_fg = False
               self.labels_checked = False
            case 'L':
               self.rm_fg = False
               self.labels_checked = True
            case _:
                self.rm_fg = True
                self.labels_checked = False
       

    def check_update_ready(self):
        update_file = APP_DIR / "update_ready.json"

        if not update_file.exists():
            return

        try:
            with open(
                update_file,
                "r",
                encoding="utf-8"
            ) as file:
                update_info = json.load(file)

            version = update_info["version"]
            zip_path = update_info["zip_path"]
            temp_dir = update_info["temp_dir"]

            logger.info(
                "Update ready to install: %s",
                version
            )

            reply = QMessageBox.question(
                self,
                "QC Release Update",
                f"Version {version} is available.\n\n"
                "Would you like to update now?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )

            if reply == QMessageBox.Yes:

                if start_update_install(
                    version,
                    zip_path,
                    temp_dir
                ):

                    logger.info(
                        "User accepted update %s",
                        version
                    )

                    # Remove the notification file so it
                    # isn't detected again.
                    try:
                        update_file.unlink()
                    except Exception:
                        logger.exception(
                            "Could not remove update_ready.json"
                        )

                    # This triggers your normal closeEvent().
                    QApplication.quit()

            else:

                logger.info(
                    "User declined update %s",
                    version
                )

                try:
                    update_file.unlink()
                except Exception:
                    logger.exception(
                        "Could not remove update_ready.json"
                    )

        except Exception:
            logger.exception(
                "Error processing available update"
            )

    def create_save_file(self,filename):
     try:
       state = {
              
              "cached_RM_check_in_values":self.cached_RM_check_in_values,
              "cached_component_check_in_values":self.cached_component_check_in_values,
              "cached_label_check_in_values":self.cached_label_check_in_values,
              "cached_test_values":self.cached_test_values,
              "cached_skip_values":self.cached_skip_values,
              "recent_requests":self.recent_requests,
              "to_be_tested":self.to_be_tested,
              "batches_released":self.batches_released,
              "labels_created":self.labels_created,
              "batches_searched":self.batches_searched,
              "test_sheets_searched":self.test_sheets_searched,
              "tests_requested":self.tests_requested,
              "total_price_of_tests":self.total_price_of_tests,
       } 
       if isinstance(self.most_recent_request, list):
          state["most_recent_request"] = self.most_recent_request
       elif isinstance(self.most_recent_request,raw_material_data): 
          state["most_recent_request"] = self.most_recent_request.list_form()
       
       if not os.path.exists(APP_DIR / "Save_Files"): os.makedirs(APP_DIR / "Save_Files")
       save_path = APP_DIR / "Save_Files" / f"{filename}"
       with open(save_path, "w", encoding="utf-8") as file:
            json.dump(state, file, indent=4)

       logger.info("Program state saved")

     except Exception as e:
        logger.exception(e)
        logger.exception("Could not save program state")

    def load_save_file(self,file):
       try:
        with open(file, "r", encoding="utf-8") as f:
             state = json.load(f)
        self.most_recent_request = state.get("most_recent_request", None)

        self.cached_RM_check_in_values = state.get(
            "cached_RM_check_in_values", {}
        )

        self.cached_component_check_in_values = state.get(
            "cached_component_check_in_values", {}
        )

        self.cached_label_check_in_values = state.get(
            "cached_label_check_in_values", {}
        )

        self.cached_test_values = state.get(
            "cached_test_values", []
        )

        self.cached_skip_values = state.get(
            "cached_skip_values", []
        )

        self.recent_requests = state.get(
            "recent_requests", []
        )

        self.to_be_tested = state.get(
            "to_be_tested", []
        )

        self.batches_released = state.get(
            "batches_released", 0
        )

        self.labels_created = state.get(
            "labels_created", 0
        )

        self.batches_searched = state.get(
            "batches_searched", 0
        )

        self.test_sheets_searched = state.get(
            "test_sheets_searched", 0
        )

        self.tests_requested = state.get(
            "tests_requested", 0
        )

        self.total_price_of_tests = state.get(
            "total_price_of_tests", 0
        )

        self.update_table()
        self.update_test_table()
        logger.info("Program state loaded")

       except Exception as e:
         logger.exception(e)
         logger.exception("Could not load program state")
          
    def open_clicked(self):
        save_folder = APP_DIR / "Save_Files"
        if save_folder.exists():
            start_location = str(save_folder)
        else:
            start_location = str(APP_DIR)
        filename, _ = QFileDialog.getOpenFileName(
        self,
        "Open File",
        start_location,
        "All Files (*.*)"
        )

        if filename:
           self.load_save_file(filename)

    def save_as_clicked(self):
        save_folder = APP_DIR / "Save_Files"
        if save_folder.exists():
         start_location = str(save_folder)
        else:
         start_location = str(APP_DIR)

        filename, _ = QFileDialog.getSaveFileName(
        self,
        "Save As",
        start_location,
        "JSON Files (*.json);;All Files (*.*)"
        )
        if filename:
          self.create_save_file(filename)
        

    def update_selected_range(self,selection):
       self.selected_date_range = selection
       return

    def report_finished(self,file):
        self.report_progress_bar.setValue(100)
        logger.info("Report finished")
        os.startfile(str(file))
    def report_error(self, error):
        logger.exception(error)
        QMessageBox.critical(self, "Report Error", error)

    def update_pivot_date(self):
       value = self.report_date.date()
       self.pivot_date = value.toString("MM/dd/yy")
       logger.info(self.pivot_date)
       
       return

    def test_report(self):
        if self.rm_fg: self.rm_report()
        elif not self.rm_fg: self.fg_report()
        else: return

    def rm_report(self):

        self.cache_test_data_values(self.configs['rm_test_request_sheet_ID'])
        self.cache_skip_values(self.configs['rm_skip_log_ID'])
        self.find_sle_changes("rm_sles.json")
        
        self.report_progress_bar.setValue(0)
        if self.selected_date_range == "ytd":
            months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

        

            converted_date = convert_between_date_formats(self.pivot_date)
            month_num = sanitized_to_int(converted_date.split("/")[0])
            year = converted_date.split("/")[2]



            for i in range(month_num):
                month = months[i]
                month_year = f"{month} {year}".upper()

                self.cache_check_in_values(
                    self.configs['RM_check_in_sheet_ID'],
                    month_year,
                    'R'
                )
        if self.selected_date_range == "month":
            months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
            converted_date = convert_between_date_formats(self.pivot_date)
            month_num = sanitized_to_int(converted_date.split("/")[0])
            year = converted_date.split("/")[2]
            



            month = months[month_num-1]
            month_year = f"{month} {year}".upper()

            self.cache_check_in_values(
                self.configs['RM_check_in_sheet_ID'],
                month_year,
                'R'
            )

        if self.selected_date_range == "week":
            months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
            converted_date = convert_between_date_formats(self.pivot_date)
            month_num = sanitized_to_int(converted_date.split("/")[0])
            year = converted_date.split("/")[2]






            month = months[month_num-2]
            month_year = f"{month} {year}".upper()
            #print(month_year)

            self.cache_check_in_values(
                self.configs['RM_check_in_sheet_ID'],
                month_year,
                'R'
            )

            month = months[month_num-1]
            month_year = f"{month} {year}".upper()

            self.cache_check_in_values(
                self.configs['RM_check_in_sheet_ID'],
                month_year,
                'R'
            )

        #print(month_year)
        self.report_worker = ReportWorker(
        self.selected_date_range,
        self.pivot_date,
        self.cached_skip_values,
        self.cached_test_values,
        self.cached_RM_check_in_values,
        month_year,
        self.configs['testing_log_sheet_ID'],
        get_test_data(
            self.configs['rm_skip_log_ID'],
            "SLE Status",
            "!A25:C30"
        )['values'],
        APP_DIR / "Reports" /
        f"RM_QC_Report_{self.pivot_date.replace('/', '-')}.pdf",
        self.changes
    )

        self.report_worker.progress.connect(self.report_progress_bar.setValue)
        self.report_worker.finished.connect(lambda file: self.report_finished(APP_DIR / "Reports" /
                f"RM_QC_Report_{self.pivot_date.replace('/', '-')}.pdf"))
        self.report_worker.error.connect(
            lambda error: self.report_error(error)
        )

        self.report_worker.start()

    def fg_report(self,):

        self.cache_test_data_values(self.configs['fg_test_request_sheet_ID'])
        self.cache_skip_values(self.configs['fg_skip_log_ID'])
        self.find_sle_changes("fg_sles.json")
        
        self.report_progress_bar.setValue(0)
        sheets = ["PROD First Shift 2026", "PROD Second Shift 2026", "PROD Powders 2026"]
        for sheet in sheets:
            self.cache_check_in_values(self.configs['FG_log_ID'],sheet,'F')

        self.report_worker = ReportWorker(
        self.selected_date_range,
        self.pivot_date,
        self.cached_skip_values,
        self.cached_test_values,
        self.cached_FG_log_values,
        convert_date_to_month_year(todays_date()),
        self.configs['testing_log_sheet_ID'],
        get_test_data(
            self.configs['fg_skip_log_ID'],
            "SLE Status",
            "!A25:C30"
        )['values'],
        APP_DIR / "Reports" /
        f"FG_QC_Report_{self.pivot_date.replace('/', '-')}.pdf",
        self.changes,
        'F'
    )

        self.report_worker.progress.connect(self.report_progress_bar.setValue)
        self.report_worker.finished.connect(lambda file: self.report_finished(APP_DIR / "Reports" /
                f"FG_QC_Report_{self.pivot_date.replace('/', '-')}.pdf"))
        self.report_worker.error.connect(
            lambda error: self.report_error(error)
        )

        self.report_worker.start()

    def edit_config_clicked(self):
       try:
          os.startfile(str(APP_DIR/"config.ini"))
       except Exception as e:
          self.show_error(str(e))

    def cache_rm_clicked(self):
       try:
        self.cache_check_in_values(self.configs['RM_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'R')
        QMessageBox.information(self,"Done","RM Check In Values for " + str(convert_date_to_month_year(todays_date())) + " cached successfully.")
       except Exception as e:
          logger.exception("RM Cache Failed")
          self.show_error(e)
    def cache_comp_clicked(self):
           try:
            self.cache_check_in_values(self.configs['component_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'P')
            QMessageBox.information(self,"Done","Component Check In Values for " + str(convert_date_to_month_year(todays_date())) + " cached successfully.")
           except Exception as e:
              logger.exception("Component Cache Failed")
              self.show_error(e)
    def cache_label_clicked(self):
           try:
            self.cache_check_in_values(self.configs['label_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'L')
            QMessageBox.information(self,"Done","Label Check In Values for " + str(convert_date_to_month_year(todays_date())) + " cached successfully.")
           except Exception as e:
              logger.exception("Label Cache Failed")
              self.show_error(e)
    def cache_test_clicked(self):
           try:
            self.cache_test_data_values(self.configs['rm_test_request_sheet_ID'])
            QMessageBox.information(self,"Done","Test data values cached successfully.")
            self.cache_skip_values(self.configs['rm_skip_log_ID'])
            QMessageBox.information(self,"Done","Skip data values cached successfully.")
           except Exception as e:
              logger.exception("Test Cache Failed")
              self.show_error(e)
    def closeEvent(self, a0):
        logger.info("GENERATING SESSION REPORT...")
        self.endtime = t()
        r = run_report(self.starttime,self.endtime,self.batches_released,self.batches_searched,self.test_sheets_searched,self.labels_created,self.tests_requested,self.total_price_of_tests)
        r.print_run_report()
        self.create_save_file("qc_release_save_" + tt.strftime("%Y%m%d-%H%M%S")+ ".json")
        logger.info("CLOSING SESSION..." + "\n")
        return super().closeEvent(a0)
        
    def write_batch_to_file(self):
       try:
          
        with open(APP_DIR / "saved_batches.txt", "a") as f:
          f.write(','.join(self.most_recent_request.list_form()))
          f.write("\n")
       except Exception as e:
          logger.error(e)
          logger.error("FAILED TO WRITE TO SAVED BATCHES")
          return
       logger.info("Saved batch ID " + self.most_recent_request.batchID + " in saved batches")
       return
          
    def update_sle_data(self,filename):
     
            sles = {} 

            for entry in self.cached_skip_values:
                  if len(entry) < 4: continue
                  try:  
                    title = entry[2] + " " + entry[3]
                    sles[title] = sanitized_to_int(entry[0])
                  except Exception as e:
                        logger.exception(e)
                        logger.exception("Could not save SLE statuses")
                        continue
            save_path = APP_DIR / filename
            with open(save_path, "w", encoding="utf-8") as file:
                json.dump(sles, file, indent=4)
        
                logger.info("SLE STATUSES SAVED")

    def fetch_sle_data(self,filename):
        if not os.path.exists(APP_DIR / filename):
           return {}
        save_path = APP_DIR / filename

        with open(save_path, "r", encoding="utf-8") as file:
            sles = json.load(file)  
        return sles
    def find_sle_changes(self,filename):
        old_sles = self.fetch_sle_data(filename)
        self.update_sle_data(filename)
        new_sles = self.fetch_sle_data(filename)
        changed_sles = {}

        for key in old_sles.keys() | new_sles.keys():
            if old_sles.get(key) != new_sles.get(key):
                changed_sles[key] = {
                    "old": old_sles.get(key),
                    "new": new_sles.get(key)
                }

        self.changes = changed_sles
    def get_selected_cell_batch_data(self,row,column):
        selected_cell = self.batchdatatable.item(row,column)
        self.selected_request = self.recent_requests[selected_cell.row()]
        self.batchIDinput.setText(self.selected_request[0])
        pyperclip.copy(self.selected_request[0] + " " + self.selected_request[1] + " " + todays_date())
    def annotate_state_change(self):
       if self.annotatesheetbox.isChecked():
            self.annotate = True
       else:
            self.annotate = False

    def timestamp_state_change(self):
           if self.timestampbox.isChecked():
                self.timestamp = True
           else:
                self.timestamp = False
           self.timestamp_label.setText("")
       
    def cache_check_in_values(self,sheetID,month,type_material):

        creds = None
      # The file token.json stores the user's access and refresh tokens, and is
      # created automatically when the authorization flow completes for the first
      # time.
        if os.path.exists(APP_DIR / "sheetstoken.json"):
            creds = Credentials.from_authorized_user_file(APP_DIR / "sheetstoken.json", SCOPES)
      # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
         if creds and creds.expired and creds.refresh_token:
          creds.refresh(Request())
         else:
          flow = InstalledAppFlow.from_client_secrets_file(
              "credentials.json", SCOPES
          )
          creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open(APP_DIR / "sheetstoken.json", "w") as token:
          token.write(creds.to_json())
        try:
            service = build("sheets", "v4", credentials=creds)
        
            # Call the Sheets API
            sheet = service.spreadsheets()
            spreadsheet = service.spreadsheets().get(
                spreadsheetId=sheetID
            ).execute()
            expected_month = month.upper()
            
            sheet_name = None

            for sheet_info in spreadsheet["sheets"]:
                title = sheet_info["properties"]["title"]

                if title.upper().startswith(expected_month):
                    sheet_name = title
                    break

            if sheet_name is None:
                raise ValueError(f"Could not find worksheet for {month}")

            result = (
                sheet.values()
                .get(spreadsheetId=sheetID, range=f"'{sheet_name}'!A1:AF2000")
                .execute()
            )

            match type_material:
                       case 'R': #raw material
                          try:
                            self.cached_RM_check_in_values[month] = result
                          except Exception as e:
                             logger.debug(e)
                             return 0
                       case 'P': #component
                          try:
                            self.cached_component_check_in_values[month] = result
                          except Exception as e:
                              logger.debug(e)
                              return 0
                       case 'L': #label
                        try:
                         self.cached_label_check_in_values[month] = result
                        except Exception as e:
                            logger.debug(e)
                            return 0
                       case 'F': #finished goods
                        try:
                         self.cached_FG_log_values[month] = result
                        except Exception as e:
                            logger.debug(e)
                            return 0                      
                       case _:
                          logger.warning("Material Type Not supported")
                          return 0
           
            
        except HttpError as e:
            logger.exception(str(e))
            self.show_error(str(e))    
        return 0
    def cache_test_data_values(self,sheetID):
       try: 
        cache = get_test_data(sheetID,"Standard Test Requests","!A:M")['values']
       except TimeoutError:
            logger.exception("TIMEOUT: get_test_data - Standard Test Requests")
            self.show_error("Timed out retrieving Standard Test Requests.")
            return False 
       if isinstance(cache, str):
          logger.error("ERROR IN get_test_data() routine")
          logger.error(cache)
       elif isinstance(cache,list):
          self.cached_test_values = cache
       else:
          logger.error("Error in caching test values")
    def cache_skip_values(self,sheetID):
       logger.info("Attempting to cache skip values")
       try:
            cache = get_test_data(sheetID,"SLE Status","!D:BC")['values']
       except TimeoutError:
             logger.exception("TIMEOUT: get_test_data - Standard Test Requests")
             self.show_error("Timed out retrieving Standard Test Requests.")
             return False
       if isinstance(cache, str):
          logger.error(cache)
       elif isinstance(cache,list):

          self.cached_skip_values = cache
       else:
          logger.error("Error in caching skip values")
          logger.error(type(cache))
       return
    def search_test_data(self,batch_data):
       test_data = 0
       try:
        i = 0
        for entry in self.cached_test_values:
            if entry[0] == batch_data.ingredientID:
                test_data = entry
                rownum = i
                break  
            i += 1
       except Exception as e:
          logger.error(e)
       if test_data == 0:
          logger.info("COULD NOT FIND TEST DATA IN CACHE. RECACHING...")
          self.cache_test_data_values(self.configs['rm_test_request_sheet_ID'])
          self.cache_test_data_values(self.configs['fg_test_request_sheet_ID'])
          
         
       i = 0
       for entry in self.cached_test_values:
                     try:  
   
                      if entry[0] == batch_data.ingredientID:

                          test_data = entry
                          rownum = i
                          
                          break  
                     
                     except Exception as e:
                      logger.error(e)
                     i += 1
       if test_data == 0:
          logger.error("COULD NOT FIND TEST DATA")
          return 0
       else:
          skip_value = self.get_skip_value(batch_data)
          try:
            if entry[7] == "PENDING" or entry[7] == None:
              price = 0
            else: price = entry[7]
          except Exception as e:
             logger.exception(e)
             price = 0
          data = td(ingredientID=entry[0],ingredient_name=entry[1],heavy_metals=yes_no_to_bool(entry[2]),routine_micros=yes_no_to_bool(entry[3]),standard_request=entry[4],request_method = entry[5],request_specs = entry[6],standard_price=price,skip=skip_value)
          return data
    def get_skip_value(self,batch):
              #return False #fix skip value check
              skip_data = "Not Found"
              
              column = None
              b = None
              if batch.type_material == 'R':
                column2 = batch.vendor
                bid = batch.batchID
                ingid = batch.ingredientID
              elif batch.type_material == 'F':
                  column2 = batch.ingredientID
                  bid = batch.batchID[5:12]
                  ingid = batch.ingredientID[-4:]


              try:

               
               for entry in self.cached_skip_values:
                    if not entry: continue

                    
                    if entry[2] == ingid and entry[3] == column2:
                       i = 0
                       for b in entry:

                          if bid == b:
                            column = i
                            break
                          i += 1  
              except Exception as e:
                 logger.error(e)
                 
              try:
                
                skip_data = skip_value_by_column(column)
              except Exception as e:
                  logger.error(e)
                  
              if str(skip_data) == "Not Found":
                 logger.info("COULD NOT FIND SKIP DATA IN CACHE. RECACHING...")
                 self.cache_skip_values(self.configs['rm_skip_log_ID'])
                 try:
                        for entry in self.cached_skip_values:
                                            
                            if entry[2] == batch.ingredientID and entry[3] == batch.vendor:
                               i = 0
                               for id in entry:
                                 if id == batch.batchID:
                                   column = i - 4
                                   break
                                 i += 1   
                 except Exception as e:
                           logger.error(e)
                           
                 try:
                    skip_data = skip_value_by_column(column)
                 except Exception as e:
                    logger.error(e)
                    logger.error("COULD NOT FIND SKIP DATA")
                    return 0
              if str(skip_data) == "Not Found":
                 logger.error("COULD NOT FIND SKIP DATA")
                 return 0
              else: return skip_data
    

    
    def _search_cached_sheet(self, batchID, type_material):

        logger.debug(
            f"Search requested: batchID={batchID!r}, "
            f"type_material={type_material!r}"
        )

        SHEET_COLUMNS = {
        "R": {
            "batchID": "BATCH ID",
            "ingredientID": "INGREDIENT ID",
            "ingredient_name": "INGREDIENT DESCRIPTION",
            "vendor": "VENDOR",
            "vendor_lot_num": "VENDOR'S LOT #",
            "expiration_date": "EXPIRATION DATE",
            "num_of_containers": "# OF CTNS",
            "is_duplicate_lot": "PREVIOUS LOT?"
        },

        "P": {
            "batchID": "BATCH ID",
            "ingredientID": "INGREDIENT ID",
            "ingredient_name": "INGREDIENT DESCRIPTION",
            "vendor": "VENDOR",
            "vendor_lot_num": "VENDOR'S LOT #",
            "PO_num": "PO #",
            "expiration_date": "EXPIRATION DATE",
            "num_of_containers": "# OF CTNS"
        },

        "L": {
            "date": "DATE RECEIVED",
            "batchID": "JETPACK ITEM ID",
            "ingredientID": "JETPACK ITEM ID",
            "ingredient_name": "ITEM DESCRIPTION",
            "vendor": "VENDOR",
            "PO_num": "PO #",
            "num_of_containers": "NO. OF PIECES"
        },

        "F": {
            "batchID": "LOT NUMBER",
            "ingredientID": "SKU",
            "ingredient_name": "PRODUCT NAME"
        },
    }
        batchID = batchID.strip()

        if not batchID:
            self.show_error("NO BATCH ID PROVIDED")
            return 1

        if type_material not in SHEET_COLUMNS:
            logger.warning("Material Type Not supported")
            return 0

        columns = SHEET_COLUMNS[type_material]
        date = todays_date()

        # Retrieve the appropriate cached sheet
        try:
            match type_material:

                case 'R':
                    month = month_from_batchID(batchID)
                    sheetData = self.cached_RM_check_in_values[month]

                case 'P':
                    month = month_from_batchID(batchID)
                    sheetData = self.cached_component_check_in_values[month]

                case 'L':
                    date = self.label_request_date

                    if date == 0:
                        date, ok = QInputDialog.getText(
                            self,
                            "Label Receiving Date",
                            "Please input the label receiving date (MM/DD/YYYY)"
                        )

                        if not ok:
                            logger.info("USER CANCELLED LABEL REQUEST")
                            return 0

                        self.label_request_date = date

                    month = convert_date_to_month_year(date)
                    sheetData = self.cached_label_check_in_values.get(month)

                    if sheetData is None:
                        logger.info(f"Label cache miss for {month}")
                        return None

                case 'F':
                    sheetData = self.cached_FG_log_values

        except Exception:
            logger.exception("Unable to retrieve cached sheet data")
            return 0

        # Prepare sheets for searching
        try:
            if type_material == 'F':
                sheet_names = [
                    "PROD First Shift 2026",
                    "PROD Second Shift 2026",
                    "PROD Powders 2026"
                ]

                datasets = [
                    sheetData[sheet]["values"]
                    for sheet in sheet_names
                ]

            else:
                datasets = [sheetData["values"]]

            if type_material == 'L':
                requested_date = parse_date(date)

                logger.debug(
                    f"Requested label receiving date: "
                    f"{date!r} -> {requested_date}"
                )

        except Exception:
            logger.exception("Unable to access sheet values")
            return 0

        # Search for the requested batch
        raw_material_info = None
        matched_row = None

        try:
            for values in datasets:

                # Diagnostic logging
                logger.debug(f"Searching for batch: {batchID!r}")
                logger.debug(f"Number of cached rows: {len(values)}")
                logger.debug(f"Expected batch column: {columns['batchID']!r}")

                # Display the first five cached rows
                for i, entry in enumerate(values[:5]):
                    logger.debug(f"Cached row {i}: {entry!r}")

                # Search unparsed data for the batch ID
                for i, entry in enumerate(values, start=1):
                    if any(batchID in str(cell) for cell in entry):
                        logger.debug(
                            f"FOUND UNPARSED MATCH at row {i}: {entry!r}"
                        )

                # Continue with normal search
                for row, entry in parse_sheet_rows(
                    values,
                    first_column_name="BATCH ID"
                ):

                    entry_batch = str(
                        entry.get(columns["batchID"], "")
                    ).strip()

                    if row <= 10:
                        logger.debug(
                            f"Row {row}: Parsed batch ID = {entry_batch!r}"
                        )

        # Continue with the existing matching logic
                    if row <= 10:
                        logger.debug(
                        f"Row {row}: Parsed batch ID = {entry_batch!r}"
                    )
                    if type_material in ('R', 'P'):

                        if entry_batch == batchID[:8]:
                            raw_material_info = entry
                            matched_row = row
                            break

                    elif type_material == 'F':

                        if entry_batch == batchID:
                            raw_material_info = entry
                            matched_row = row

                    elif type_material == 'L':

                        if entry_batch != batchID:
                            continue

                        if columns["date"] not in entry:
                            raise KeyError(
                                f"Receiving date column missing. "
                                f"Available columns: {list(entry.keys())}"
                            )

                        entry_date = entry[columns["date"]]

                        logger.debug(
                            f"Matching label ID found at row {row}. "
                            f"Sheet date: {entry_date!r}, "
                            f"Requested date: {date!r}"
                        )

                        if not entry_date:
                            continue

                        try:
                            parsed_entry_date = parse_date(entry_date)

                        except ValueError:
                            logger.warning(
                                f"Invalid receiving date at row {row}: "
                                f"{entry_date!r}"
                            )
                            continue

                        if parsed_entry_date == requested_date:

                            logger.info(
                                f"Label {batchID} matched at row {row}"
                            )

                            raw_material_info = entry
                            matched_row = row
                            break

                        else:
                            logger.debug(
                                f"Date mismatch: {parsed_entry_date} "
                                f"!= {requested_date}"
                            )

                if raw_material_info is not None and type_material != 'F':
                    break

        except Exception:
            logger.exception("Error while searching sheet data")
            return 0

        if raw_material_info is None:
            logger.warning(f"Batch {batchID} not found")
            return None

        # Helper function for accessing a field by column name
        def get(field, default=""):
            column = columns.get(field)

            if column is None:
                return default

            return raw_material_info.get(column, default)

        # Construct the appropriate material object
        try:
            match type_material:

                case 'R':
                    data = raw_material_data(
                        batchID=get("batchID")[:8],
                        ingredientID=get("ingredientID")[:8],
                        ingredient_name=get("ingredient_name"),
                        vendor=get("vendor"),
                        vendor_lot_num=get("vendor_lot_num"),
                        expiration_date=get("expiration_date"),
                        num_of_containers=get("num_of_containers"),
                        is_duplicate_lot=get("is_duplicate_lot"),
                        row=matched_row
                    )

                case 'P':
                    data = raw_material_data(
                        batchID=get("batchID"),
                        ingredientID=get("ingredientID"),
                        ingredient_name=get("ingredient_name"),
                        vendor=get("vendor"),
                        vendor_lot_num=get("vendor_lot_num"),
                        PO_num=get("PO_num"),
                        expiration_date=get("expiration_date"),
                        num_of_containers=get("num_of_containers"),
                        row=matched_row
                    )

                case 'L':
                    data = raw_material_data(
                        batchID=get("batchID"),
                        ingredientID=get("ingredientID"),
                        ingredient_name=get("ingredient_name"),
                        vendor=get("vendor"),
                        vendor_lot_num=0,
                        PO_num=get("PO_num"),
                        expiration_date="N/A",
                        num_of_containers=get("num_of_containers"),
                        row=matched_row
                    )

                case 'F':
                    data = raw_material_data(
                        batchID=get("batchID"),
                        ingredientID=get("ingredientID"),
                        ingredient_name=get("ingredient_name"),
                        vendor=get("ingredientID")[:3],
                        vendor_lot_num=0,
                        PO_num=0,
                        expiration_date="N/A",
                        num_of_containers=0,
                        row=matched_row
                    )

        except Exception:
            logger.exception("Unable to construct material data")
            return 0

        return data
    def search_data_from_sheet(self, batchID, type_material):

        # First attempt: search existing cache
        result = self._search_cached_sheet(batchID, type_material)

        if result is not None:
            return result

        # Batch not found: refresh cache
        logger.info(
            f"Batch {batchID} not found. Refreshing cache."
        )

        try:
            self.refresh_sheet_cache(type_material)

        except Exception:
            logger.exception("Failed to refresh sheet cache")
            return 0

        # Second attempt: search refreshed cache
        result = self._search_cached_sheet(batchID, type_material)

        if result is None:
            logger.warning(
                f"Batch {batchID} not found after refreshing cache"
            )
            return 0

        return result

    def refresh_sheet_cache(self, type_material):

        match type_material:

            case 'R':
                self.cache_check_in_values(self.configs['RM_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'R')

            case 'P':
                self.cache_check_in_values(self.configs['component_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'P')

            case 'L':
                self.cache_check_in_values(self.configs['label_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'L')

            case 'F':
                self.cache_check_in_values(self.configs['FG_check_in_sheet_ID'],convert_date_to_month_year(todays_date()),'F')

            case _:
                raise ValueError(
                    f"Unsupported material type: {type_material}"
                )
    def update_table(self):
       table = self.batchdatatable
       table.setRowCount(len(self.recent_requests))
       table.setColumnCount(10)
       table.setHorizontalHeaderLabels(["Batch ID", "Ingredient ID", "Name", "Vendor", "Vendor Lot #", "Expiration Date", "# Containers", "Duplicate Lot", "PO #", "Remove?"])

       for i, ([batchID,ingredientID,name,vendor,vendornum,expdate,numcontainers,duplot,ponum,type_material]) in enumerate(self.recent_requests):
          batch = QTableWidgetItem(batchID)
          ingredient = QTableWidgetItem(ingredientID)
          item_name = QTableWidgetItem(name)
          item_vendor = QTableWidgetItem(vendor)
          item_vendornum = QTableWidgetItem(vendornum)
          item_exp = QTableWidgetItem(expdate)
          num_of_conts = QTableWidgetItem(numcontainers)
          item_duplot = QTableWidgetItem(duplot)
          item_ponum = QTableWidgetItem(ponum)
          table.setItem(i, 0, batch)
          table.setItem(i, 1, ingredient)
          table.setItem(i, 2, item_name)
          table.setItem(i, 3, item_vendor)
          table.setItem(i, 4, item_vendornum)
          table.setItem(i, 5, item_exp)
          table.setItem(i, 6, num_of_conts)
          table.setItem(i, 7, item_duplot)
          table.setItem(i, 8, item_ponum)
          remove_button = QPushButton("✕") 
          remove_button.setStyleSheet(""" QPushButton { 
            color: red; 
            font-size: 16px; 
            font-weight: bold; 
            border: none; 
            background: transparent; 
            } QPushButton:hover { 
            color: darkred; 
            } """)
            # Store the current row index with the button 
          remove_button.clicked.connect( lambda checked=False, row=i: self.remove_recent_item(row) )  
          table.setCellWidget(i, 9, remove_button)
       self.batchdatatable = table
       if self.rm_fg: self.update_test_table()
       return
    
    def update_test_table(self):
           table = self.testingtable
           table.setRowCount(len(self.to_be_tested))
           table.setColumnCount(4)
           table.setHorizontalHeaderLabels(["Batch ID", "Ingredient ID","Name","Remove?"])
    
           for i, ([batchID,ingredientID,name,vendor,vendornum,expdate,numcontainers,duplot,ponum,type_material]) in enumerate(self.to_be_tested):
              if batchID[0] == 'P': continue
              batch = QTableWidgetItem(batchID)
              ingredient = QTableWidgetItem(ingredientID)
              item_name = QTableWidgetItem(name)
              table.setItem(i, 0, batch)
              table.setItem(i, 1, ingredient)
              table.setItem(i, 2, item_name)
              # Remove button 
              remove_button = QPushButton("✕") 
              remove_button.setStyleSheet(""" QPushButton { 
              color: red; 
              font-size: 16px; 
              font-weight: bold; 
              border: none; 
              background: transparent; 
              } QPushButton:hover { 
              color: darkred; 
              } """)
              # Store the current row index with the button 
              remove_button.clicked.connect( lambda checked=False, row=i: self.remove_test_item(row) ) 
              table.setCellWidget(i, 3, remove_button)
           self.testingtable = table
           return

    def remove_test_item(self, row): 
       # Make sure the row is still valid 
       if 0 <= row < len(self.to_be_tested): 
          # Remove the corresponding entry from the underlying list 
          del self.to_be_tested[row] 
        # Rebuild the table 
       self.update_test_table()
    def remove_recent_item(self, row): 
       # Make sure the row is still valid 
       if 0 <= row < len(self.recent_requests): 
          # Remove the corresponding entry from the underlying list 
          del self.recent_requests[row] 
        # Rebuild the table 
       self.update_table()

    def create_labels_rm(self,batch_data):
        filename = "Labels/" + str(batch_data.ingredientID) + "-" + str(batch_data.batchID) + " label.pdf"
        label = Canvas(filename, pagesize= (10*inch, 5.5*inch))
        label.setFont("Times-Bold",75)
        label.drawString(0.5*inch,4*inch,"QC RM RELEASE")
        label.setFont("Times-Roman",35)
        label.drawString(0.5*inch,3*inch,"Item: ")
        label.drawString(6*inch,3*inch,"Lot: ")
        label.drawString(0.5*inch,2*inch,"Date: ")
        label.drawString(6*inch,2*inch,"By: ")
        label.drawString(1.5*inch,1*inch,"Expiration Date: ")
        label.setFont("Times-Bold",40)
        label.drawString(2*inch,3*inch,str(batch_data.ingredientID))
        label.drawString(7.5*inch,3*inch,str(batch_data.batchID))
        label.drawString(2*inch,2*inch,todays_date())
        label.drawString(7.5*inch,2*inch,self.configs['initials'])
        label.drawString(5*inch,1*inch,batch_data.expiration_date)
        #drawing = Drawing()
        #drawing.add(Line(1*inch,4*inch,2*inch,4*inch))
        label.save()
        #renderPDF.drawToFile(drawing, filename)
        return filename
    def create_labels_comp(self,batch_data):
        filename = "Labels/" + str(batch_data.ingredientID) + "-" + str(batch_data.batchID) + " label.pdf"
        label = Canvas(filename, pagesize= (10*inch, 5.5*inch))
        label.setFont("Times-Bold",50)
        label.drawString(0.5*inch,4*inch,"QC COMPONENT RELEASE")
        label.setFont("Times-Roman",35)
        label.drawString(0.5*inch,1*inch,"Name: ")
        label.drawString(6*inch,3*inch,"Lot: ")
        label.drawString(0.5*inch,1.5*inch,"Date: ")
        label.drawString(0.5*inch,2.25*inch,"Component Code: ")
        label.drawString(6*inch,1.5*inch,"By: ")
        label.drawString(0.5*inch,3*inch,"PO: ")
        label.setFont("Times-Bold",40)
        label.drawString(7.5*inch,3*inch,str(batch_data.batchID))
        label.drawString(2*inch,1.5*inch,todays_date())
        label.drawString(7.5*inch,1.5*inch,self.configs['initials'])
        label.drawString(2*inch,3*inch,batch_data.PO_num)
        label.drawString(5*inch,2.25*inch,batch_data.ingredientID)
        label.setFont("Times-Bold",20)
        label.drawString(2*inch,1*inch,str(batch_data.ingredient_name))
        #drawing = Drawing()
        #drawing.add(Line(1*inch,4*inch,2*inch,4*inch))
        label.save()
        #renderPDF.drawToFile(drawing, filename)
        return filename
    def create_labels_labels(self,batch_data):
        filename = "Labels/" + str(batch_data.ingredientID) + "-" + tt.strftime("%Y%m%d") + " label.pdf"
        label = Canvas(filename, pagesize= (10*inch, 5.5*inch))
        label.setFont("Times-Bold",50)
        label.drawString(1.5*inch,4.5*inch,"QC LABEL RELEASE")
        label.setFont("Times-Roman",35)
        label.drawString(0.5*inch,3.75*inch,"Product: ")
        label.drawString(0.5*inch,3*inch,"PO: ")
        label.drawString(4*inch,3*inch,"Date: ")
        label.drawString(0.5*inch,2*inch,"Label Code: ")
        label.drawString(0.5*inch,1*inch,"By: ")
        label.setFont("Times-Bold",40)
        label.drawString(1.5*inch,3*inch,batch_data.PO_num)
        label.drawString(5.5*inch,3*inch,todays_date())
        label.drawString(1.5*inch,1*inch,self.configs['initials'])
        label.drawString(4*inch,2*inch,batch_data.ingredientID)
        label.setFont("Times-Bold",25)
        label.drawString(2.5*inch,3.75*inch,str(compact_label_name(batch_data.ingredient_name)))
        #drawing = Drawing()
        #drawing.add(Line(1*inch,4*inch,2*inch,4*inch))
        label.save()
        #renderPDF.drawToFile(drawing, filename)
        return filename
    def create_labels_clicked(self):
       if not self.rm_fg and not self.labels_checked: return
       if not self.most_recent_request:
          self.display_clicked()
       if not self.selected_request: 
          try:
           request = self.most_recent_request
          except:
             logger.error("NO BATCH ID PROVIDED")
             self.show_error("NO BATCH ID PROVIDED")
             return
       else: request = self.selected_request
       request = self.most_recent_request
       batch_data = request
       if batch_data == None or batch_data.batchID in (0, 1):
          logger.error("NO BATCH ID PROVIDED")
          self.show_error("NO BATCH ID PROVIDED")
          return
       try:
        type_material = batch_data.batchID[0]
        if self.labels_checked:
            type_material = 'L'
        match type_material:
            case 'R':
                
                filename = self.create_labels_rm(batch_data)
                if sanitized_to_int(batch_data.num_of_containers) <= 100:
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "Print " + batch_data.num_of_containers + " labels")
                else: 
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "WARNING: " + batch_data.num_of_containers + " LABELS REQUESTED. ASK FOR CLARITY.")
                if self.timestamp:
                    batch_data.row = row_num = str(int(batch_data.batchID[4] + batch_data.batchID[5] + batch_data.batchID[6]) + 1)
                    try:
                        timestamp_sample(self.configs['RM_check_in_sheet_ID'],batch_data.row)
                        self.timestamp_label.setText("Sample Timestamped")
                    except TimeoutError:
                        logger.exception("TIMEOUT: timestamp_sample")
                        self.show_error("Google Sheets timed out while timestamping the sample.")
            
          
            case 'P':
                filename = self.create_labels_comp(batch_data) 
                if sanitized_to_int(batch_data.num_of_containers) <= 100:
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "Print " + batch_data.num_of_containers + " labels")
                else: 
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "WARNING: " + batch_data.num_of_containers + " LABELS REQUESTED. ASK FOR CLARITY.")
                if self.timestamp:
                    batch_data.row = row_num = str(int(batch_data.batchID[4] + batch_data.batchID[5] + batch_data.batchID[6]) + 1)
                    try:
                        timestamp_sample(self.configs['component_check_in_sheet_ID'],batch_data.row)
                        self.timestamp_label.setText("Sample Timestamped")
                    except TimeoutError:
                        logger.exception("TIMEOUT: timestamp_sample")
                        self.show_error("Google Sheets timed out while timestamping the sample.")                        
            case 'L':
                filename = self.create_labels_labels(batch_data) 
                if sanitized_to_int(batch_data.num_of_containers) <= 100:
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "Print " + batch_data.num_of_containers + " labels")
                else: 
                    self.create_labels_label.setText("Labels created in " + filename + '\n' + "WARNING: " + batch_data.num_of_containers + " LABELS REQUESTED. ASK FOR CLARITY.")
                if self.timestamp:
                    try:
                        timestamp_sample(self.configs['label_check_in_sheet_ID'],batch_data.row,"!M")
                        self.timestamp_label.setText("Sample Timestamped")
                    except TimeoutError:
                        logger.exception("TIMEOUT: timestamp_sample")
                        self.show_error("Google Sheets timed out while timestamping the sample.")                                
            case _: 
                self.create_labels_label.setText("Error in creating labels")
                return
        
        self.labelsthread.filename = filename
        self.labelsthread.configs = self.configs
        self.labelsthread.start()
        self.labels_created.append([batch_data.ingredientID + " " + batch_data.batchID, "SUCCESSFULLY CREATED LABELS"])
        if self.timestamp:
            self.batches_released.append([batch_data.ingredientID + " " + batch_data.batchID + " ", "BATCH RELEASED"])
       except Exception as e:
          logger.error(str(e))
          self.show_error(str(e)) 
          self.labels_created.append([batch_data.ingredientID + " " + batch_data.batchID+ " ", "FAILED TO CREATE LABELS"])
          return
      
    def display_clicked(self):
        self.timestamp_label.setText("")
        self.progressBar.setValue(0)
        batchID = self.batchIDinput.text().upper()
        rm = self.rm_fg
        try:
            type_material = batchID[0]
        except Exception as e:
            logger.error(e)
            self.show_error("NO BATCH ID PROVIDED")
            return
        if len(batchID) < 7:
            try:
               self.batches_searched.append([batchID + " ", "FAILED TO FIND"])
               self.progressBar.setValue(0)
               self.recent_data_label.setText("Could not find batch data")
               logger.warning("Could not find batch data")
            except Exception:
                logger.exception("FATAL APPLICATION ERROR")
            return
        if not rm and self.labels_checked:
            type_material = 'L'

        if not rm and not self.labels_checked:
           type_material = 'F'
        self.progressBar.setValue(5)
        batch_data = self.search_data_from_sheet(batchID,type_material)
        self.progressBar.setValue(10)
        if batch_data == 1: 
           self.batches_searched.append([batchID + " ", "FAILED TO FIND"])
           self.progressBar.setValue(0)
           return
        if batch_data == 0:          
            match type_material:
               case 'R':
                  sheetID = self.configs['RM_check_in_sheet_ID'] 
               case 'P':
                  sheetID = self.configs['component_check_in_sheet_ID'] 
               case 'L':
                    sheetID = self.configs['label_check_in_sheet_ID']
               case 'F':
                    sheetID = self.configs['FG_log_ID']
               case _:
                  self.recent_data_label.setText("Material Type Not Supported")
                  logger.warning("Material Type Not Supported")
                  self.batches_searched.append([batchID + " ", "FAILED TO FIND"])
                  return
            self.progressBar.setValue(15)
            date = 0
            if type_material == 'L':
                date = self.label_request_date
                if date == 0:
                    try:
                            date,ok = QInputDialog.getText(self,"Label Recieving Date","Please input the label recieving date (MM/DD/YYYY)")
                            #print(date)
                            self.label_request_date = date
                            logger.info(date)
                            if not ok or not date:
                             logger.info("USER CANCELLED LABEL REQUEST")
                             return 0

                
                            
                    except Exception as e:
                        logger.exception(str(e))
                        self.show_error("ERROR IN INPUT")
                    return
                print(date)
                month = convert_date_to_month_year(date)
                print(month)
            elif type_material == 'F': 

               sheets = ["PROD First Shift 2026", "PROD Second Shift 2026", "PROD Powders 2026"]
               for sheet in sheets:
                  self.cache_check_in_values(sheetID,sheet,type_material)
            else: month = month_from_batchID(batchID)
            if type_material == 'L' and not date:
                logger.info("USER CANCELLED LABEL REQUEST")
                self.progressBar.setValue(0)
                self.recent_data_label.setText("USER CANCELLED LABEL REQUEST")
                return 0
            self.progressBar.setValue(20)

            if rm:self.cache_check_in_values(sheetID,month,type_material)
            self.progressBar.setValue(30)
            #print("here")
            batch_data=self.search_data_from_sheet(batchID,type_material)
            self.progressBar.setValue(40)
        if batch_data == 0:
           self.recent_data_label.setText("Could not find batch data")
           logger.warning("Could not find batch data")
           self.progressBar.setValue(0)
           self.batches_searched.append([batchID + " ", "FAILED TO FIND"])
           return
        batch_data.print_data()
        self.batches_searched.append([batchID + " ",batch_data.ingredientID + " ","FOUND SUCCESSFULLY"])
        if type_material != 'F': pyperclip.copy(batch_data.ingredientID + " " + batch_data.batchID + " " + todays_date())
        batch_data.type_material = type_material
        self.most_recent_request = batch_data
        self.write_batch_to_file()
        self.progressBar.setValue(50)
        self.recent_requests.append(batch_data.list_form())
        if type_material == 'R': self.to_be_tested.append(batch_data.list_form())
        self.progressBar.setValue(75)
        self.update_table()
        self.recent_data_label.setText(batch_data.batchID + "," + batch_data.ingredientID + "," + batch_data.ingredient_name)
        self.progressBar.setValue(100)
    def confirm_test_price(self, batch, price):
        reply = QMessageBox.question(
        self,
        "Confirm Test Request",
        f"Batch ID: {batch.batchID}\n"
        f"Ingredient: {batch.ingredient_name}\n"
        f"Estimated testing cost: ${price:,.2f}\n\n"
        "Do you want to proceed with testing?",
        QMessageBox.Ok | QMessageBox.Cancel,
        QMessageBox.Cancel
    )

        return reply == QMessageBox.Ok   
    def show_about(self):
        QMessageBox.about(
        self,
        "About QC Release",
        "<h2>QC Release</h2>"
        f"<p>Version {APP_VERSION}</p>"
        "<p>Quality Control Release Management System</p>"
        "<p>Developed by: Elijah Holder</p>"
        "<p>A suite of tools for Jetpack Shipping's QC Department. Capable of collecting batch data, finding test records, creating release labels, creating SSF sheets, and creating summary reports.</p>"
    )
    def search_sheet_clicked(self):
       if not self.batchIDinput:self.display_clicked()
        #this multithreading mess should move all the searching, annotating, and opening of a test sheet into another thread
       self.search_sheet_worker = search_sheet_worker()
       self.search_sheet_worker.configs = self.configs
       batchID = self.batchIDinput.text().upper()
       type_material = batchID[0]
       if len(batchID) < 7 or (len(batchID) > 7 and len(batchID) < 9):
            self.batches_searched.append([batchID + " ", "FAILED TO FIND"])
            self.progressBar.setValue(0)
            self.recent_data_label.setText("Could not find batch data")
            logger.warning("Could not find batch data")
            return
       if self.labels_checked and not self.rm_fg:
            type_material = 'L'
       if not self.rm_fg and not self.labels_checked:
          type_material = 'F'
       self.search_sheet_worker.most_recent_request = self.search_data_from_sheet(batchID,type_material)
       self.search_sheet_worker.folder_id = "1Iikfd-BISs3jXv74PU8130DSPTI9o_2L"
       self.search_sheet_worker.selected_request = self.selected_request
       self.search_sheet_worker.annotate = self.annotate
       self.search_sheet_worker.type_material = type_material
       self.search_sheet_worker.error.connect(self.show_error)
       self.search_sheet_worker.progress.connect(self.update_test_sheet_progress_bar)
       self.search_sheet_worker.complete.connect(self.kill_search_thread)
       self.search_sheet_thread = QThread()
       self.search_sheet_thread.started.connect(self.search_sheet_worker.find_test_data_sheet)
       self.search_sheet_worker.moveToThread(self.search_sheet_thread)
       self.search_sheet_thread.start()

       if type_material == 'F':
        self.search_sheet_worker1 = search_sheet_worker()
        self.search_sheet_worker1.most_recent_request = self.search_data_from_sheet(batchID,type_material)
        self.search_sheet_worker1.folder_id = "1RD9Il2wWnMONohgkbCkQ142sUfkW0zXs"
        self.search_sheet_worker1.selected_request = self.selected_request
        self.search_sheet_worker1.annotate = self.annotate
        self.search_sheet_worker1.type_material = type_material
        self.search_sheet_worker1.error.connect(self.show_error)
        self.search_sheet_worker1.progress.connect(self.update_test_sheet_progress_bar)
        self.search_sheet_worker1.complete.connect(self.kill_search_thread)
        self.search_sheet_thread1 = QThread()
        self.search_sheet_thread1.started.connect(self.search_sheet_worker1.find_test_data_sheet)
        self.search_sheet_worker1.moveToThread(self.search_sheet_thread1)
        self.search_sheet_thread1.start()



    def show_checkbox_popup(self,batch):
        dialog = QtWidgets.QDialog(self)    
        dialog.setWindowTitle(f"{batch.ingredientID} {batch.batchID} Information")
        dialog.resize(400, 150)
        layout = QtWidgets.QVBoxLayout(dialog)

        checkboxes = []

        options = [
            "Dietary Ingredient?",
            "Heavy Metals on COA?",
            "Micros on COA?",
        ]

        for option in options:
            checkbox = QtWidgets.QCheckBox(option)
            layout.addWidget(checkbox)
            checkboxes.append(checkbox)

        button = QtWidgets.QPushButton("OK")
        layout.addWidget(button)

        button.clicked.connect(dialog.accept)

        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            selected = [
                checkbox.text()
                for checkbox in checkboxes
                if checkbox.isChecked()
            ]


            return selected

        return []   
    def release_clicked(self):
       self.display_clicked()
       self.search_sheet_clicked()
       self.create_labels_clicked()

    def tustinbuttonclicked(self):

        self.tustinbar.setValue(0)
        progress_chunk = 50 / 8

        dummy_batch = raw_material_data(
            "", "", "", "", "", "", "", "", "", ""
        )

        dummy_test_data = td(
            "", "", "", True, "", "", "", "", ""
        )

        def is_pending(value):
            return str(value).strip().upper() == "PENDING"

        def needs_recache(data):
            return (
                data == 0
                or is_pending(data.standard_request)
                or is_pending(data.standard_price)
            )

        # Erase previous SSF entries
        for i in range(8):

            progress = (i + 1) * progress_chunk

            success1 = write_to_ssf(
                dummy_batch,
                dummy_test_data,
                self.configs["ssf_sheet_ID"],
                self.configs["testing_log_sheet_ID"],
                11 + i,
                blank=True
            )

            if success1 != "PASS":
                self.show_error(success1)
                return

            self.tustinbar.setValue(math.floor(progress))

        i = 0
        self.tustinbar.setValue(50)

        for entry in self.to_be_tested.copy():

            if i > 7:
                return

            batch = list_form_to_class_form(entry)

            if batch.type_material not in ("R", "F"):
                continue

            progress = 50 + (i + 1) * progress_chunk

            tmp_ingredient_ID = batch.ingredientID

            # Select appropriate test data and skip log
            if batch.type_material == "R":

                rm = True

                test_data_sheet = self.configs[
                    "rm_test_request_sheet_ID"
                ]

                skip_log_sheet = self.configs[
                    "rm_skip_log_ID"
                ]

            elif batch.type_material == "F":

                rm = False

                test_data_sheet = self.configs[
                    "fg_test_request_sheet_ID"
                ]

                skip_log_sheet = self.configs[
                    "fg_skip_log_ID"
                ]

                batch.ingredientID = batch.ingredientID[-4:]

            self.cache_test_data_values(test_data_sheet)
            self.cache_skip_values(skip_log_sheet)

            # =============================================
            # FIRST SEARCH
            # =============================================

            data = self.search_test_data(batch)

            # =============================================
            # RECACHE AND RETRY ONCE IF MISSING OR PENDING
            # =============================================

            if needs_recache(data):

                if data == 0:
                    reason = "INGREDIENT NOT FOUND"
                else:
                    reason = "TEST DATA PENDING"

                logger.info(
                    f"INGREDIENT ID: {batch.ingredientID} - "
                    f"{reason}. REFRESHING TEST DATA CACHE."
                )

                self.cache_test_data_values(test_data_sheet)

                # Second and final search
                data = self.search_test_data(batch)

                if data == 0:

                    logger.warning(
                        f"INGREDIENT ID: {batch.ingredientID} "
                        "STILL NOT FOUND AFTER RECACHING"
                    )

                elif needs_recache(data):

                    logger.info(
                        f"INGREDIENT ID: {batch.ingredientID} "
                        "STILL PENDING AFTER RECACHING. "
                        "CONTINUING NORMALLY."
                    )

                else:

                    logger.info(
                        f"UPDATED TEST DATA FOUND FOR "
                        f"{batch.ingredientID}"
                    )

            # Restore finished goods ingredient ID
            if batch.type_material == "F":
                batch.ingredientID = tmp_ingredient_ID

            # Default test data if ingredient remains missing
            if data == 0:

                data = td(
                    ingredientID=batch.ingredientID,
                    ingredient_name=batch.ingredient_name,
                    heavy_metals=True,
                    routine_micros=True,
                    standard_request="",
                    standard_price=0,
                    skip=False,
                    rm_fg=rm
                )

            if batch.type_material == "F":
                data.rm_fg = False

            # =============================================
            # DUPLICATE LOT CHECK
            # =============================================

            if yes_no_to_bool(batch.is_duplicate_lot):

                self.tests_requested.append([
                    batch.batchID + " " + batch.ingredientID + " ",
                    "TEST SKIPPED DUE TO LOT DUPLICATION"
                ])

                logger.info(
                    f"BATCH ID: {batch.batchID} "
                    "SKIPPED DUE TO LOT DUPLICATION"
                )

                self.show_error(
                    f"BATCH ID: {batch.batchID} "
                    "SKIPPED DUE TO LOT DUPLICATION"
                )

                self.remove_test_item(
                    self.to_be_tested.index(entry)
                )

                self.update_test_table()

                continue

            # =============================================
            # ARL CHECK
            # =============================================

            arl_brands = ["ROS", "KLO", "ALE"]

            if not data.rm_fg and (
                batch.vendor in arl_brands
                or not data.routine_micros
            ):

                self.tests_requested.append([
                    batch.batchID + " " + batch.ingredientID + " ",
                    "SEND TO ARL"
                ])

                logger.info(
                    f"BATCH ID: {batch.batchID} "
                    "SKIPPED, SEND TO ARL"
                )

                self.show_error(
                    f"BATCH ID: {batch.batchID} "
                    "SKIPPED, MUST BE SENT TO ARL"
                )

                self.remove_test_item(
                    self.to_be_tested.index(entry)
                )

                self.update_test_table()

                continue

            # =============================================
            # PRICE CHECK
            # =============================================

            if (
                is_pending(data.standard_price)
                or data.standard_price is None
                or str(data.standard_price).strip() == ""
            ):
                data.standard_price = 0

            price = sanitized_to_int(data.standard_price)

            if price >= 500:

                if not self.confirm_test_price(batch, price):

                    logger.info(
                        f"BATCH ID: {batch.batchID} "
                        "CANCELLED DUE TO PRICE"
                    )

                    self.tests_requested.append([
                        batch.batchID + " "
                        + batch.ingredientID + " ",
                        f"TEST CANCELLED - ESTIMATED COST ${price}"
                    ])

                    self.remove_test_item(
                        self.to_be_tested.index(entry)
                    )

                    self.update_test_table()

                    continue

            # =============================================
            # WRITE TO SSF
            # =============================================

            result = write_to_ssf(
                batch,
                data,
                self.configs["ssf_sheet_ID"],
                self.configs["testing_log_sheet_ID"],
                11 + i
            )

            # =============================================
            # SLE SKIP HANDLING
            # =============================================

            if result == "SKIPPED":

                hm = False
                routine_micros = False

                logger.info(
                    f"BATCH ID: {batch.batchID} SKIPPED"
                )

                selected = self.show_checkbox_popup(batch)

                if "Dietary Ingredient?" in selected:

                    data.standard_request = "ID"

                    data.request_specs = (
                        "Conforms to Reference Standard"
                    )

                    data.standard_price = 140

                if "Heavy Metals on COA?" not in selected:
                    hm = True

                if "Micros on COA?" not in selected:
                    routine_micros = True

                data.skip = False
                data.heavy_metals = hm
                data.routine_micros = routine_micros

                result = write_to_ssf(
                    batch,
                    data,
                    self.configs["ssf_sheet_ID"],
                    self.configs["testing_log_sheet_ID"],
                    11 + i,
                    skip_rm=True
                )

                if result != "PASS":

                    self.show_error(result)

                    continue

                self.tests_requested.append([
                    batch.batchID + " " + batch.ingredientID + " ",
                    "TEST SKIPPED DUE TO SLE STATUS"
                ])

                self.show_error(
                    f"BATCH ID: {batch.batchID} "
                    "SKIPPED DUE TO SLE STATUS"
                )

                self.update_test_table()

                if not selected:
                    continue

            if result != "PASS":

                self.show_error(result)

                continue

            # =============================================
            # UPDATE PROGRESS
            # =============================================

            self.tustinbar.setValue(math.floor(progress))

            i += 1

            price = 0

            data.print_data()

            # =============================================
            # CALCULATE PRICE AND GENERATE REPORT
            # =============================================

            if data.heavy_metals:

                price += self.heavy_metals_price

                if data.routine_micros:

                    price += self.routine_micros_price

                    if not is_pending(data.standard_request):

                        if not is_pending(data.standard_price):

                            price += sanitized_to_int(
                                data.standard_price
                            )

                        self.tests_requested.append([
                            batch.batchID + " "
                            + batch.ingredientID + " ",
                            "REQUESTED HEAVY METALS, "
                            "ROUTINE MICROS, AND "
                            + data.standard_request
                            + " BY METHOD OF "
                            + data.request_method
                            + " FOR AN ESTIMATED TOTAL PRICE OF $"
                            + str(price)
                        ])

                    else:

                        self.tests_requested.append([
                            batch.batchID + " "
                            + batch.ingredientID + " ",
                            "REQUESTED HEAVY METALS, "
                            "AND ROUTINE MICROS "
                            "FOR AN ESTIMATED TOTAL PRICE OF $"
                            + str(price)
                        ])

                elif not is_pending(data.standard_request):

                    self.tests_requested.append([
                        batch.batchID + " "
                        + batch.ingredientID + " ",
                        "REQUESTED HEAVY METALS, AND "
                        + data.standard_request
                        + " BY METHOD OF "
                        + data.request_method
                        + " FOR AN ESTIMATED TOTAL PRICE OF $"
                        + str(price)
                    ])

                else:

                    self.tests_requested.append([
                        batch.batchID + " "
                        + batch.ingredientID + " ",
                        "REQUESTED HEAVY METALS, "
                        "FOR AN ESTIMATED TOTAL PRICE OF $"
                        + str(price)
                    ])

            else:

                self.tests_requested.append([
                    batch.batchID + " " + batch.ingredientID + " ",
                    "NO HEAVY METALS REQUESTED"
                ])

            self.total_price_of_tests += sanitized_to_int(price)

            self.remove_test_item(
                self.to_be_tested.index(entry)
            )

            self.update_test_table()

        self.tustinbar.setValue(100)

       
    def kill_search_thread(self,complete,id,error):
       if complete:
          self.test_sheets_searched.append([id + " ",error])
          self.search_sheet_thread.quit()  
    def update_test_sheet_progress_bar(self,progress):
       self.testsheetprogressbar.setValue(progress)
    def show_error(self, message):
        QMessageBox.critical(
            self,
            "Error",
            message
        )
    def report_issue(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Report an Issue")
        dialog.resize(500, 400)

        layout = QVBoxLayout(dialog)

        layout.addWidget(QLabel("Issue Category:"))

        category = QComboBox()
        category.addItems([
            "Bug / Error",
            "Incorrect Data",
            "Connection Issue",
            "Feature Request",
            "Other"
        ])
        layout.addWidget(category)

        layout.addWidget(QLabel("Subject:"))

        subject = QLineEdit()
        layout.addWidget(subject)

        layout.addWidget(QLabel("Describe the issue:"))

        description = QTextEdit()
        description.setPlaceholderText(
            "Describe what happened and what you expected to happen..."
        )
        layout.addWidget(description)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )

        buttons.button(QDialogButtonBox.Ok).setText("Submit Report")

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec_() == QDialog.Accepted:

            if not description.toPlainText().strip():
                QMessageBox.warning(
                    self,
                    "Missing Description",
                    "Please enter a description of the issue."
                )
                return

            self.send_issue_report(
                category.currentText(),
                subject.text(),
                description.toPlainText()
            )

    def send_issue_report(self, category, subject, description):

        recipient = "e.holder@jetpackshipping.com"

        email_subject = f"QC Release - {category}: {subject}"

        body = (
            f"QC RELEASE ISSUE REPORT\n\n"
            f"Category: {category}\n"
            f"Timestamp: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
            f"Application Version: {APP_VERSION}\n\n"
            f"DESCRIPTION:\n"
            f"{description}\n"
        )

        url = QUrl(f"mailto:{recipient}")

        query = QUrlQuery()
        query.addQueryItem("subject", email_subject)
        query.addQueryItem("body", body)

        url.setQuery(query)

        if not QDesktopServices.openUrl(url):
            QMessageBox.warning(
                self,
                "Email Error",
                "Unable to open the default email application."
            )
    def show_release_notes(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("QC Release - Release Notes")
        dialog.resize(750, 600)

        layout = QVBoxLayout(dialog)

        version_label = QLabel("Installed version: 1.2.0")
        layout.addWidget(version_label)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        layout.addWidget(browser)

        button_layout = QHBoxLayout()

        refresh_button = QPushButton("Refresh")
        close_button = QPushButton("Close")

        button_layout.addStretch()
        button_layout.addWidget(refresh_button)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

        def load_notes():

            try:
                notes = self.get_release_notes()

                formatted_notes = markdown.markdown(
                    notes,
                    extensions=["tables", "fenced_code"]
                )

                browser.setHtml(formatted_notes)

            except Exception as e:

                logger.error(f"Failed to retrieve release notes: {e}")

                browser.setHtml(
                    "<h2>Unable to retrieve release notes</h2>"
                    f"<p>{html.escape(str(e))}</p>"
                )

        refresh_button.clicked.connect(load_notes)
        close_button.clicked.connect(dialog.accept)

        load_notes()

        dialog.exec_()
    def get_release_notes(self):
        owner = "eholder102"
        repo = "GUI-QC-Release"

        url = f"https://api.github.com/repos/{owner}/{repo}/releases"

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        notes = ""

        for release in response.json():

            if release["draft"] or release["prerelease"]:
                continue

            name = release["name"] or release["tag_name"]
            date = (release["published_at"] or "")[:10]
            body = release["body"] or "No release notes provided."

            notes += (
                f"# {name}\n\n"
                f"**Released:** {date}\n\n"
                f"{body}\n\n"
                "---\n\n"
            )

        return notes or "No published releases found."   
    def check_for_updates(self):

        current_version = APP_VERSION

        try:
            release = get_latest_release()
            latest_version = release["tag_name"]

            if not update_available(
                current_version,
                latest_version
            ):

                QMessageBox.information(
                    self,
                    "Check for Updates",
                    "QC Release is up to date!\n\n"
                    f"Installed version: {current_version}\n"
                    f"Latest version: {latest_version}"
                )

                return

            reply = QMessageBox.question(
                self,
                "Update Available",
                "A new version of QC Release is available.\n\n"
                f"Installed version: {current_version}\n"
                f"Latest version: {latest_version}\n\n"
                "Would you like to download the update?",
                QMessageBox.Yes | QMessageBox.Cancel,
                QMessageBox.Cancel
            )

            if reply == QMessageBox.Yes:
                self.download_application_update()

        except Exception as e:

            logger.exception("Failed to check for updates")

            QMessageBox.warning(
                self,
                "Update Check Failed",
                "Unable to check for updates.\n\n"
                f"Error: {e}"
            ) 
    def download_application_update(self):

        app_dir = Path(__file__).resolve().parent

        python_path = app_dir / "Python" / "python.exe"
        updater_path = app_dir / "update.py"

        self.update_process = QProcess(self)

        self.update_process.setProgram(str(python_path))

        self.update_process.setArguments([
            str(updater_path),
            str(APP_VERSION),
            "--check"
        ])

        self.update_process.setWorkingDirectory(str(app_dir))

        self.update_process.finished.connect(
            self.update_download_finished
        )

        self.actionCheckForUpdates.setEnabled(False)

        self.update_process.start()
    def update_download_finished(self, exit_code, exit_status):

        self.actionCheckForUpdates.setEnabled(True)

        app_dir = Path(__file__).resolve().parent
        update_info = app_dir / "update_ready.json"

        if (
            exit_code != 0
            or exit_status != QProcess.NormalExit
            or not update_info.is_file()
        ):

            QMessageBox.warning(
                self,
                "Update Failed",
                "The update could not be downloaded.\n"
                "Please check the application log."
            )

            return

        QMessageBox.information(
            self,
            "Update Downloaded",
            "The update has been downloaded successfully.\n\n"
            "It is ready for installation."
        )
    def show_user_guide(self):

        documentation_dir = (
            Path(__file__).resolve().parent / "Documentation"
        )

        dialog = QDialog(self)
        dialog.setWindowTitle("QC Release - User Guide")
        dialog.resize(1000, 700)

        layout = QVBoxLayout(dialog)

        splitter = QSplitter(Qt.Horizontal)

        # Navigation panel
        tree = QTreeWidget()
        tree.setHeaderHidden(True)
        tree.setMinimumWidth(220)

        # Documentation viewer
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)

        splitter.addWidget(tree)
        splitter.addWidget(browser)

        splitter.setSizes([250, 750])
        search = QLineEdit()
        search.setPlaceholderText("Search user guide...")
        layout.addWidget(search)
        layout.addWidget(splitter)

        # Documentation chapters
        chapters = {
            "Release": {
                "Materials": "raw_materials.md",
                "Components": "components.md",
                "Labels": "labels.md",
                "Finished Goods":"finished_goods.md",
                "Annotate Sheet": "annotations.md",
                "Release Labels": "release_labels.md"

            },

            "Laboratory Testing": {
                "Tustin SSF": "tustin.md",
                "Testing Costs": "testing_costs.md",
                "Duplicate Lots": "duplicate_lots.md",
                "SLE Status": "sle_status.md"
            },
            "Reports": {
               "Date Ranges":"date_range.md",
               "Incoming Ingredients":"incoming.md",
               "SLE skips":"sle_skips.md",
               "Tested":"tested_lots.md",
               "Estimated Total Cost": "estimated_cost.md",
               "Skip Lot Status and Changes":"skip_lot.md",
               "Top 25 Ingredients":"top_25_ingredients.md"
            },
            "Application": {
                "Configuration": "configuration.md",
                "Troubleshooting": "troubleshooting.md",
                "Reporting Issues": "reporting_issues.md",
                "Updating": "updating.md"
            }
        }

        for category, pages in chapters.items():

            parent = QTreeWidgetItem(tree, [category])

            for title, filename in pages.items():

                item = QTreeWidgetItem(parent, [title])
                item.setData(0, Qt.UserRole, filename)

        tree.expandAll()

        def filter_topics(text):

            text = text.lower().strip()

            for i in range(tree.topLevelItemCount()):

                parent = tree.topLevelItem(i)
                matches = False

                for j in range(parent.childCount()):

                    child = parent.child(j)

                    filename = child.data(0, Qt.UserRole)
                    path = documentation_dir / filename

                    content = child.text(0).lower()

                    if path.is_file():
                        content += path.read_text(
                            encoding="utf-8"
                        ).lower()

                    visible = (
                        text in content
                        or text in parent.text(0).lower()
                    )

                    child.setHidden(not visible)

                    if visible:
                        matches = True

                parent.setHidden(not matches)

            tree.expandAll()

        search.textChanged.connect(filter_topics)
        def load_page(item, column):

            filename = item.data(0, Qt.UserRole)

            if not filename:
                return

            path = documentation_dir / filename

            if not path.is_file():

                browser.setPlainText(
                    "Documentation for this topic "
                    "is not yet available."
                )

                return

            try:

                content = path.read_text(encoding="utf-8")

                if markdown is not None:

                    formatted = markdown.markdown(
                        content,
                        extensions=[
                            "tables",
                            "fenced_code",
                            "toc"
                        ]
                    )

                    browser.document().setBaseUrl(
                        QUrl.fromLocalFile(
                            str(documentation_dir) + "/"
                        )
                    )

                    browser.setHtml(formatted)

                else:

                    browser.setPlainText(content)

            except Exception as e:

                logger.exception(
                    "Failed to load user guide"
                )

                browser.setPlainText(str(e))

        tree.itemClicked.connect(load_page)

        # Close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

        # Display introduction by default
        first_item = tree.topLevelItem(0).child(0)

        tree.setCurrentItem(first_item)
        load_page(first_item, 0)

        dialog.exec_()
    
    


if __name__ == "__main__":

    LOG_DIR = APP_DIR / "LOGS"
    LOG_DIR.mkdir(exist_ok=True)

    LOG_FILE = LOG_DIR / f"debug_{datetime.now():%Y%m%d_%H%M%S}_{os.getpid()}.log"

    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=10,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
    )

    handler.setFormatter(formatter)

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.addHandler(handler)

    logging.getLogger("PIL").setLevel(logging.WARNING)
    logging.getLogger("PIL.PngImagePlugin").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.INFO)
    logging.getLogger("googleapiclient").setLevel(logging.INFO)
    logging.getLogger("googleapiclient.discovery").setLevel(logging.INFO)
    logging.getLogger("googleapiclient.discovery").setLevel(logging.INFO)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)


    logger.debug(
        "\n--APPLICATION LAUNCHED AT "
        + str(datetime.now())
        + "--\n"
    )
    config_regenerated = False
    logger.info(f"Version {APP_VERSION}")
    try:
        config = read_config()
    except Exception as e:
       logger.exception(e)
       logger.error("Error reading config.ini. Deleting to regenerate")
       os.remove(APP_DIR / "config.ini")
       try:
          config_regenerated = True
          config = read_config()
       except Exception as e:
        logger.exception(e)
        logger.error("Persistent error reading config.ini.")
    logger.info(config)
    try:
        app = QApplication(sys.argv)
        app.setWindowIcon(QIcon(str(APP_DIR / "jetpack_icon.ico")))
        window = MyApp()
        window.config_regenerated = config_regenerated
        window.configs = config
        window.show()
        if window.config_regenerated:
           window.show_error("Config file regenerated. Please re-edit any custom configs")
        check_for_updates()
        update_timer = QTimer()
        update_timer.timeout.connect(window.check_update_ready)
        update_timer.start(1000)
        sys.exit(app.exec_())
    except Exception as e:
        logger.error(e)
        logger.exception("FATAL APPLICATION ERROR")
        sys.exit(app.exec_())
        raise
        
