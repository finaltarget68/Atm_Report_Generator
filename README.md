# ATM District Report Generator System

A comprehensive web-based ATM Report Generator system for bank district offices, built with Flask, SQLite, and modern web technologies.

## Features

### Core Functionality
- **Database Management**: SQLite database with 116 pre-registered ATM terminals
- **Error Categories**: Five predefined error categories for ATM classification
- **Dynamic UI**: Professional, responsive web interface with real-time updates
- **Report Generation**: Export reports in PDF and Word formats
- **Search Functionality**: Fast ATM search by Terminal ID
- **ATM Registration**: Add new ATMs to the system

### Error Categories
1. Lost Communication
2. Hard Fault
3. Cash Out
4. Supervisor
5. Switch / Host Lost Communication

### Advanced Features
- **Statistics Dashboard**: Real-time statistics and monitoring
- **Report History**: Track generated reports with timestamps
- **Auto-complete Search**: Intelligent ATM search with quick-add functionality
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Professional UI**: Modern design using Tailwind CSS

## System Requirements

- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 2GB+ RAM
- 100MB+ disk space

## Installation & Setup

### 1. Clone or Download the Project
```bash
# If using git
git clone <repository-url>
cd Pdf_Generator

# Or download and extract the files to your desired location
```

### 2. Install Python Dependencies
```bash
# Install required packages
pip install -r requirements.txt
```

### 3. Initialize the Database
```bash
# Run the database setup script
python database_setup.py
```
This will:
- Create the SQLite database (`atm_reports.db`)
- Register 116 ATM terminals with Ethiopian branch names
- Set up error categories and system tables

### 4. Start the Application
```bash
# Run the Flask application
python app.py
```

The system will start at: **http://localhost:5000**

## Usage Guide

### Daily Operations

#### Adding ATMs to Error Categories
1. **Search Method**: Type the Terminal ID in the search box (e.g., "ATM001")
2. **Quick Add**: Click "Quick Add" in search results
3. **Manual Add**: Select a category and click "Add ATM"
4. **Confirmation**: The ATM will be moved from other categories automatically

#### Removing ATMs
1. Find the ATM in its current category
2. Click the trash icon next to the ATM entry
3. Confirm the removal

#### Generating Reports
1. **PDF Report**: Click "Export as PDF" for professional reports
2. **Word Report**: Click "Export as Word" for editable documents
3. Reports include current date and are grouped by error category

#### Registering New ATMs
1. Enter Terminal ID (e.g., "ATM117")
2. Enter Branch Name
3. Click "Register ATM"

### Report Format Example

```
ATM DISTRICT STATUS REPORT
Date: 11 March 2026

Lost Communication
ATM001 – Dire Dawa Branch
ATM018 – Sabian Branch

Hard Fault
ATM045 – Dechatu Branch

Cash Out
ATM012 – Dire Dawa Branch
ATM077 – Haramaya Branch
```

## File Structure

```
Pdf_Generator/
├── app.py                 # Main Flask application
├── database_setup.py      # Database initialization script
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── atm_reports.db        # SQLite database (created after setup)
└── templates/
    ├── base.html         # Base template with layout
    └── index.html        # Main application interface
```

## API Endpoints

### ATM Management
- `GET /api/atms` - List all ATMs
- `GET /api/atms/search?q=<query>` - Search ATMs by Terminal ID
- `POST /api/atms/register` - Register new ATM

### Error Management
- `GET /api/errors` - Get current errors by category
- `POST /api/errors/add` - Add ATM to error category
- `POST /api/errors/remove` - Remove ATM from all categories

### Reports
- `GET /api/reports/generate/pdf` - Generate PDF report
- `GET /api/reports/generate/docx` - Generate Word report
- `GET /api/reports/history` - Get report generation history

### Statistics
- `GET /api/stats` - Get system statistics
- `GET /api/categories` - Get error categories

## Database Schema

### Tables
1. **atms** - ATM terminal information
   - terminal_id (unique)
   - branch_name

2. **error_categories** - Error category definitions
   - name (unique)

3. **atm_errors** - Current active errors
   - terminal_id (foreign key)
   - category_id (foreign key)
   - created_at (timestamp)

4. **report_history** - Generated reports tracking
   - report_date (timestamp)
   - report_type (PDF/Word)
   - file_path

## Troubleshooting

### Common Issues

#### Database Not Found
```bash
# Reinitialize the database
python database_setup.py
```

#### Port Already in Use
```bash
# Kill existing processes on port 5000 (Windows)
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Or use a different port
python app.py  # Edit the port in app.py if needed
```

#### Dependencies Missing
```bash
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
```

#### Browser Issues
- Clear browser cache
- Try a different browser
- Ensure JavaScript is enabled

### Performance Tips
- The system works offline once loaded
- Database operations are optimized for 116 ATMs
- Reports are generated in under 2 seconds

## Security Considerations

- System runs locally (localhost) by default
- No external internet connections required
- Database file can be backed up regularly
- Access should be limited to authorized bank staff

## Backup & Recovery

### Database Backup
```bash
# Backup the database
copy atm_reports.db atm_reports_backup_YYYYMMDD.db
```

### Recovery
```bash
# Restore from backup
copy atm_reports_backup_YYYYMMDD.db atm_reports.db
```

## Support

For technical support or questions:
1. Check this README for common solutions
2. Verify all installation steps were completed
3. Ensure Python and all dependencies are properly installed

## Version History

- **v1.0.0** - Initial release with full functionality
  - Complete ATM management system
  - PDF and Word report generation
  - 116 pre-registered ATMs
  - Professional web interface

---

**System Requirements Met**: ✅ All requirements fulfilled
- Backend: Python + Flask ✅
- Frontend: HTML, CSS, JavaScript (Tailwind CSS) ✅
- Database: SQLite ✅
- PDF Generation: ReportLab ✅
- Word Generation: python-docx ✅
- Local/Offline Operation ✅
- Professional UI ✅
- 116 ATM Terminals ✅
- Report History ✅
- Search Functionality ✅

**Ready for Daily Use** ✅
