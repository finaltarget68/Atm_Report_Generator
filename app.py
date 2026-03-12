from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import RGBColor
import tempfile

app = Flask(__name__)
CORS(app)
app.secret_key = 'atm_report_generator_secret_key_2024'

# Database configuration
DATABASE = 'atm_reports.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database if it doesn't exist"""
    if not os.path.exists(DATABASE):
        from database_setup import create_database
        create_database()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/atms/list')
def list_all_atms():
    """Get all ATMs with full details for listing"""
    conn = get_db_connection()
    atms = conn.execute('SELECT terminal_id, branch_name, atm_name FROM atms ORDER BY terminal_id').fetchall()
    conn.close()
    return jsonify([dict(atm) for atm in atms])

@app.route('/api/atms')
def get_atms():
    """Get all ATMs"""
    conn = get_db_connection()
    atms = conn.execute('SELECT terminal_id, branch_name, atm_name FROM atms ORDER BY terminal_id').fetchall()
    conn.close()
    return jsonify([dict(atm) for atm in atms])

@app.route('/api/atms/search')
def search_atms():
    """Search ATMs by terminal ID"""
    query = request.args.get('q', '').upper()
    conn = get_db_connection()
    atms = conn.execute(
        'SELECT terminal_id, branch_name, atm_name FROM atms WHERE terminal_id LIKE ? ORDER BY terminal_id',
        (f'%{query}%',)
    ).fetchall()
    conn.close()
    return jsonify([dict(atm) for atm in atms])

@app.route('/api/categories')
def get_categories():
    """Get all error categories"""
    conn = get_db_connection()
    categories = conn.execute('SELECT id, name FROM error_categories ORDER BY id').fetchall()
    conn.close()
    return jsonify([dict(cat) for cat in categories])

@app.route('/api/errors')
def get_errors():
    """Get current errors grouped by category"""
    conn = get_db_connection()
    
    # Get all categories
    categories = conn.execute('SELECT id, name FROM error_categories ORDER BY id').fetchall()
    
    result = {}
    for category in categories:
        # Get ATMs in this category
        errors = conn.execute('''
            SELECT a.terminal_id, a.branch_name, a.atm_name, ae.reason, ae.start_datetime
            FROM atm_errors ae
            JOIN atms a ON ae.terminal_id = a.terminal_id
            WHERE ae.category_id = ?
            ORDER BY a.terminal_id
        ''', (category['id'],)).fetchall()
        
        result[category['name']] = [dict(error) for error in errors]
    
    conn.close()
    return jsonify(result)

@app.route('/api/errors/add', methods=['POST'])
def add_error():
    """Add ATM to error category"""
    data = request.json
    terminal_id = data.get('terminal_id').upper()
    category_id = data.get('category_id')
    
    conn = get_db_connection()
    
    # Check if ATM exists
    atm = conn.execute('SELECT terminal_id FROM atms WHERE terminal_id = ?', (terminal_id,)).fetchone()
    if not atm:
        conn.close()
        return jsonify({'error': 'ATM not found'}), 404
    
    # Remove from other categories first
    conn.execute('DELETE FROM atm_errors WHERE terminal_id = ?', (terminal_id,))
    
    # Add to new category
    conn.execute('INSERT INTO atm_errors (terminal_id, category_id) VALUES (?, ?)', 
                (terminal_id, category_id))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/errors/update-start-datetime', methods=['POST'])
def update_atm_start_datetime():
    """Update start datetime for an ATM error"""
    data = request.get_json()
    terminal_id = data.get('terminal_id')
    start_datetime = data.get('start_datetime')
    
    if not terminal_id or not start_datetime:
        return jsonify({'error': 'Terminal ID and start datetime are required'}), 400
    
    conn = get_db_connection()
    try:
        conn.execute('''
            UPDATE atm_errors 
            SET start_datetime = ? 
            WHERE terminal_id = ?
        ''', (start_datetime, terminal_id))
        conn.commit()
        return jsonify({'success': True})
    except sqlite3.Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/errors/update-reason', methods=['POST'])
def update_atm_reason():
    """Update reason for an ATM error"""
    data = request.get_json()
    terminal_id = data.get('terminal_id')
    reason = data.get('reason')
    
    if not terminal_id or not reason:
        return jsonify({'error': 'Terminal ID and reason are required'}), 400
    
    conn = get_db_connection()
    try:
        conn.execute('''
            UPDATE atm_errors 
            SET reason = ? 
            WHERE terminal_id = ?
        ''', (reason, terminal_id))
        conn.commit()
        return jsonify({'success': True})
    except sqlite3.Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/errors/remove', methods=['POST'])
def remove_error():
    """Remove ATM from error category"""
    data = request.json
    terminal_id = data.get('terminal_id').upper()
    
    conn = get_db_connection()
    conn.execute('DELETE FROM atm_errors WHERE terminal_id = ?', (terminal_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/reports/generate/pdf')
def generate_pdf_report():
    """Generate PDF report"""
    conn = get_db_connection()
    
    # Get current errors
    categories = conn.execute('SELECT id, name FROM error_categories ORDER BY id').fetchall()
    
    # Create temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
    temp_file.close()
    
    doc = SimpleDocTemplate(temp_file.name, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Get today's date for daily numbering
    today_date = datetime.now().strftime("%Y-%m-%d")
    
    # Check if any reports were generated today before this one
    today_reports = conn.execute('''
        SELECT COUNT(*) FROM report_history 
        WHERE report_date = ? AND report_type = 'PDF'
    ''', (today_date,)).fetchone()[0]
    
    # Get the next daily number for today
    daily_number = (today_reports or 0) + 1
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=1,  # Center
        spaceAfter=20
    )
    story.append(Paragraph("ATM DISTRICT STATUS REPORT", title_style))
    
    # Date and Time
    current_date = datetime.now().strftime("%d %B %Y")
    current_time = datetime.now().strftime("%I:%M:%S %p")
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=12,
        alignment=1,
        spaceAfter=30
    )
    story.append(Paragraph(f"Date: {current_date} | Time: {current_time} | Report #{daily_number}", date_style))
    
    # Errors by category
    has_errors = False
    for category in categories:
        errors = conn.execute('''
            SELECT a.terminal_id, a.branch_name, a.atm_name, ae.reason, ae.start_datetime
            FROM atm_errors ae
            JOIN atms a ON ae.terminal_id = a.terminal_id
            WHERE ae.category_id = ?
            ORDER BY a.branch_name ASC, a.terminal_id ASC
        ''', (category['id'],)).fetchall()
        
        if errors:
            has_errors = True
            
            # Category heading with color
            category_style = ParagraphStyle(
                'CategoryStyle',
                parent=styles['Heading2'],
                fontSize=12,  # Reduced from 14
                textColor=colors.purple,  # Changed to grape/purple color
                spaceAfter=5,   # Reduced from 10
                spaceBefore=10,  # Reduced from 20
                alignment=0  # Left align category heading
            )
            story.append(Paragraph(category['name'], category_style))
            
            # Numbered ATM list with color
            for i, error in enumerate(errors, 1):
                # Format start datetime properly
                start_datetime_text = ""
                if error['start_datetime'] and error['start_datetime'].strip():
                    # Parse and format the datetime
                    try:
                        dt_obj = datetime.strptime(error['start_datetime'], '%Y-%m-%dT%H:%M')
                        formatted_dt = dt_obj.strftime('%Y-%m-%d %H:%M')
                        start_datetime_text = f" (Started: {formatted_dt})"
                    except:
                        start_datetime_text = f" (Started: {error['start_datetime']})"
                
                if error['reason']:
                    # Single line with inline colors - ATM info in red, reason in blue
                    # Create a paragraph with mixed colors using XML-like tags
                    full_text = f"{i}. {error['terminal_id']} - {error['branch_name']} - {error['atm_name']}{start_datetime_text} ----- <font color='blue'>{error['reason']}</font>"
                    
                    # Single paragraph style
                    atm_style = ParagraphStyle(
                        'ATMStyle',
                        parent=styles['Normal'],
                        fontSize=9,  # Reduced from 11
                        textColor=colors.red,  # Default red for ATM info
                        leftIndent=15,  # Reduced from 20
                        spaceAfter=2,   # Reduced from 5
                        leading=10,     # Tight line spacing
                        alignment=0,  # Left align
                        fontName='Helvetica-Bold'  # Make text bold for visibility
                    )
                    story.append(Paragraph(full_text, atm_style))
                else:
                    # No reason - just show ATM with start datetime in red
                    full_text = f"{i}. {error['terminal_id']} - {error['branch_name']} - {error['atm_name']}{start_datetime_text}"
                    atm_style = ParagraphStyle(
                        'ATMStyle',
                        parent=styles['Normal'],
                        fontSize=9,  # Reduced from 11
                        textColor=colors.red,  # Red color
                        leftIndent=15,  # Reduced from 20
                        spaceAfter=2,   # Reduced from 5
                        leading=10,     # Tight line spacing
                        alignment=0,  # Left align
                        fontName='Helvetica-Bold'  # Make text bold for visibility
                    )
                    story.append(Paragraph(full_text, atm_style))
            
            story.append(Spacer(1, 6))  # Reduced space between categories from 12 to 6
    
    if not has_errors:
        story.append(Paragraph("No ATM errors reported.", styles['Normal']))
    
    doc.build(story)
    conn.close()
    
    # Save to report history
    save_report_history('PDF', temp_file.name)
    
    return send_file(temp_file.name, as_attachment=True, 
                    download_name=f'ATM_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
                    mimetype='application/pdf')

@app.route('/api/reports/generate/docx')
def generate_docx_report():
    """Generate Word report"""
    conn = get_db_connection()
    
    # Get today's date for daily numbering
    today_date = datetime.now().strftime("%Y-%m-%d")
    
    # Check if any reports were generated today before this one
    today_reports = conn.execute('''
        SELECT COUNT(*) FROM report_history 
        WHERE report_date = ? AND report_type = 'Word'
    ''', (today_date,)).fetchone()[0]
    
    # Get the next daily number for today
    daily_number = (today_reports or 0) + 1
    
    # Create document
    doc = Document()
    
    # Title
    title = doc.add_heading('ATM DISTRICT STATUS REPORT', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Date and Time
    current_date = datetime.now().strftime("%d %B %Y")
    current_time = datetime.now().strftime("%I:%M:%S %p")
    date_para = doc.add_paragraph(f"Date: {current_date} | Time: {current_time} | Report #{daily_number}")
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()  # Add space
    
    # Get current errors
    categories = conn.execute('SELECT id, name FROM error_categories ORDER BY id').fetchall()
    
    has_errors = False
    for category in categories:
        errors = conn.execute('''
            SELECT a.terminal_id, a.branch_name, a.atm_name, ae.reason, ae.start_datetime
            FROM atm_errors ae
            JOIN atms a ON ae.terminal_id = a.terminal_id
            WHERE ae.category_id = ?
            ORDER BY a.branch_name ASC, a.terminal_id ASC
        ''', (category['id'],)).fetchall()
        
        if errors:
            has_errors = True
            
            # Category heading with color
            category_heading = doc.add_heading(category['name'], level=2)
            category_heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
            # Apply grape/purple color to category heading
            for run in category_heading.runs:
                run.font.color.rgb = RGBColor(128, 0, 128)  # Grape/purple color
            
            # Numbered ATM list with color
            for i, error in enumerate(errors, 1):
                # Format start datetime properly
                start_datetime_text = ""
                if error['start_datetime'] and error['start_datetime'].strip():
                    # Parse and format the datetime
                    try:
                        dt_obj = datetime.strptime(error['start_datetime'], '%Y-%m-%dT%H:%M')
                        formatted_dt = dt_obj.strftime('%Y-%m-%d %H:%M')
                        start_datetime_text = f" (Started: {formatted_dt})"
                    except:
                        start_datetime_text = f" (Started: {error['start_datetime']})"
                
                if error['reason']:
                    # Create separate runs for different colors in Word
                    # First add the ATM info part in red
                    atm_text = f"{i}. {error['terminal_id']} - {error['branch_name']} - {error['atm_name']}{start_datetime_text} ----- "
                    atm_para = doc.add_paragraph()
                    atm_run = atm_para.add_run(atm_text)
                    atm_run.font.color.rgb = RGBColor(255, 0, 0)  # Red color
                    atm_run.font.bold = True  # Make it bold for visibility
                    
                    # Then add the reason part in blue
                    reason_run = atm_para.add_run(error['reason'])
                    reason_run.font.color.rgb = RGBColor(0, 0, 139)  # Blue color
                    reason_run.font.bold = True  # Make it bold for visibility
                else:
                    # No reason - just show ATM with start datetime in red
                    full_text = f"{i}. {error['terminal_id']} - {error['branch_name']} - {error['atm_name']}{start_datetime_text}"
                    atm_para = doc.add_paragraph(full_text)
                    
                    # Apply red color and bold to ATM text
                    for run in atm_para.runs:
                        run.font.color.rgb = RGBColor(255, 0, 0)  # Red color
                        run.font.bold = True  # Make it bold for visibility
            
            doc.add_paragraph()  # Space between categories
    
    if not has_errors:
        doc.add_paragraph("No ATM errors reported.")
    
    # Save temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.docx')
    temp_file.close()
    doc.save(temp_file.name)
    
    conn.close()
    
    # Save to report history
    save_report_history('Word', temp_file.name)
    
    return send_file(temp_file.name, as_attachment=True,
                    download_name=f'ATM_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx',
                    mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')

def save_report_history(report_type, file_path):
    """Save report generation to history"""
    conn = get_db_connection()
    current_date = datetime.now().strftime("%Y-%m-%d")  # Current date in YYYY-MM-DD format
    conn.execute(
        'INSERT INTO report_history (report_type, file_path, report_date) VALUES (?, ?, ?)',
        (report_type, file_path, current_date)
    )
    conn.commit()
    conn.close()

@app.route('/api/reports/history')
def get_report_history():
    """Get report generation history"""
    conn = get_db_connection()
    history = conn.execute('''
        SELECT id, report_date, report_type 
        FROM report_history 
        ORDER BY report_date DESC 
        LIMIT 50
    ''').fetchall()
    conn.close()
    return jsonify([dict(h) for h in history])

@app.route('/api/atms/register', methods=['POST'])
def register_atm():
    """Register new ATM"""
    data = request.json
    terminal_id = data.get('terminal_id').upper()
    branch_name = data.get('branch_name')
    atm_name = data.get('atm_name', 'Main Lobby ATM')  # Default name
    
    conn = get_db_connection()
    
    # Check if ATM already exists
    existing = conn.execute('SELECT terminal_id FROM atms WHERE terminal_id = ?', 
                           (terminal_id,)).fetchone()
    
    if existing:
        conn.close()
        return jsonify({'error': 'ATM already exists'}), 400
    
    # Add new ATM
    conn.execute('INSERT INTO atms (terminal_id, branch_name, atm_name) VALUES (?, ?, ?)',
                (terminal_id, branch_name, atm_name))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    conn = get_db_connection()
    
    # Total ATMs
    total_atms = conn.execute('SELECT COUNT(*) as count FROM atms').fetchone()['count']
    
    # ATMs with errors
    atms_with_errors = conn.execute('SELECT COUNT(DISTINCT terminal_id) as count FROM atm_errors').fetchone()['count']
    
    # Errors by category
    error_stats = {}
    categories = conn.execute('SELECT id, name FROM error_categories ORDER BY id').fetchall()
    
    for category in categories:
        count = conn.execute('SELECT COUNT(*) as count FROM atm_errors WHERE category_id = ?',
                           (category['id'],)).fetchone()['count']
        error_stats[category['name']] = count
    
    conn.close()
    
    return jsonify({
        'total_atms': total_atms,
        'atms_with_errors': atms_with_errors,
        'error_stats': error_stats
    })

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
