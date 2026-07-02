from flask import Flask, request, jsonify
from flask_cors import CORS
import csv
import os
import threading
from datetime import datetime

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "TradingView_Live_Trades.csv")

write_lock = threading.Lock()

def append_to_excel_fast(trade_data):
    with write_lock:  # only one writer at a time, no race on file_exists check
        file_exists = os.path.isfile(EXCEL_FILE)
        with open(EXCEL_FILE, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(['Trade ID', 'Action', 'Type', 'Date/Time', 'Signal', 'Price', 'Contracts', 'Net PnL', 'Return', 'Favorable Excursion', 'Adverse Excursion', 'Cumulative PnL', 'Duration (bars)', 'Timestamp Captured'])
            writer.writerow([
                trade_data.get('id', 'N/A'),
                trade_data.get('action', 'N/A'),
                trade_data.get('type', 'N/A'),
                trade_data.get('datetime', 'N/A'),
                trade_data.get('signal', 'N/A'),
                trade_data.get('price', 'N/A'),
                trade_data.get('size', 'N/A'),
                trade_data.get('netPnl', 'N/A'),
                trade_data.get('returnPct', 'N/A'),
                trade_data.get('favExcursion', 'N/A'),
                trade_data.get('advExcursion', 'N/A'),
                trade_data.get('cumulativePnl', 'N/A'),
                trade_data.get('duration', 'N/A'),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ])

@app.route('/webhook', methods=['POST'])
def receive_trade():
    try:
        trade_data = request.json
        print(f"⚡ CAPTURE: #{trade_data.get('id')} [{trade_data.get('action')} {trade_data.get('type')}] | Price: {trade_data.get('price')}")
        append_to_excel_fast(trade_data)
        return jsonify({"status": "success"}), 200
    except Exception as e:
        print(f"❌ Error saving trade: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print(f"🚀 Server running on http://127.0.0.1:5001")
    print(f"📂 Saving to: {EXCEL_FILE}")
    app.run(port=5001, threaded=False)  # single-threaded = requests handled one at a time, in arrival order