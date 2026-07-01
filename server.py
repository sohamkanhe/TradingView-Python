from flask import Flask, request, jsonify
from flask_cors import CORS
import csv
import os
from datetime import datetime

app = Flask(__name__)
# Allow your Chrome Extension to send data to this local server safely
CORS(app)

# The file where your trades will be saved automatically
EXCEL_FILE = "TradingView_Live_Trades.csv"

def append_to_excel_fast(trade_data):
    file_exists = os.path.isfile(EXCEL_FILE)
    
    # mode='a' opens the file at the very end. O(1) Time Complexity.
    with open(EXCEL_FILE, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        # Write headers ONLY if the file is brand new
        if not file_exists:
            writer.writerow(['Trade ID', 'Action', 'Type', 'Date/Time', 'Price', 'Contracts', 'Net PnL', 'Return', 'Timestamp Captured'])
        
        # Instantly drop the new trade at the bottom
        writer.writerow([
            trade_data.get('id', 'N/A'),
            trade_data.get('action', 'N/A'),
            trade_data.get('type', 'N/A'),
            trade_data.get('datetime', 'N/A'),
            trade_data.get('price', 'N/A'),
            trade_data.get('size', 'N/A'),
            trade_data.get('netPnl', 'N/A'),
            trade_data.get('returnPct', 'N/A'),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S") 
        ])

@app.route('/webhook', methods=['POST'])
def receive_trade():
    try:
        # Get the JSON data sent from the Chrome Extension
        trade_data = request.json
        print(f"⚡ FAST CAPTURE: #{trade_data.get('id')} [{trade_data.get('action')} {trade_data.get('type')}] | Price: {trade_data.get('price')}")
        
        # Append to the bottom of the Excel/CSV file
        append_to_excel_fast(trade_data)
        
        return jsonify({"status": "success", "message": "Trade appended rapidly to Excel"}), 200
    except Exception as e:
        print(f"❌ Error saving trade: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Local Trade Server running on http://127.0.0.1:5000")
    print(f"📂 Trades will be appended rapidly to: {os.path.abspath(EXCEL_FILE)}")
    print("Waiting for fast signals from TradingView...")
    app.run(port=5000)