# Hotel Automation System

A Python-based hotel automation system designed to simplify daily hotel operations by automating room allocation, housekeeping, guest communication, maintenance requests, and inspection requirements through a REST API.

## Features

### 1. Automated Room Allocation
- Automatically assigns suitable rooms to arriving guests.
- Considers room type, room size, floor preferences, and accessibility requirements.
- Prioritizes clean and available rooms.
- Prevents allocation of occupied or reserved rooms.

### 2. Housekeeping Management
- Automatically identifies rooms that require cleaning.
- Adds rooms to a cleaning queue.
- Prioritizes rooms required for upcoming reservations and inspections.
- Manages up to two simultaneous cleaning operations.
- Prevents cleaning of occupied rooms.

### 3. Guest Request Management
- Monitors guest-related events.
- Handles room allocation requests.
- Tracks guests waiting for room assignments.
- Supports special accommodation requirements.

### 4. Maintenance Management
- Handles room maintenance and repair requests.
- Helps prioritize pending maintenance tasks.
- Integrates with the hotel API for operational updates.

### 5. Inspection Management
- Processes room inspection notices.
- Protects designated rooms from new allocations.
- Coordinates guest relocation when required.
- Prioritizes cleaning of rooms needed for inspection.

## Technology Stack

- **Language:** Python
- **API Integration:** REST API
- **HTTP Requests:** Python Requests
- **Data Format:** JSON
- **Version Control:** Git and GitHub

## Project Structure

```text
hotel-automation/
│
├── hotel_bot.py
├── hotel_api.py
├── hotel_config.py
├── room_manager.py
├── cleaning_manager.py
├── repair_manager.py
├── guest_manager.py
├── event_manager.py
├── watch_events.py
│
├── README.md
└── .gitignore
```

*Note: The structure above represents the main project modules. Adjust it to match the files actually present in your repository.*

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sanketKhandagale/hotel_automation.git
```

### 2. Navigate to the project directory

```bash
cd hotel_automation
```

### 3. Install dependencies

```bash
pip install requests
```

### 4. Configure API credentials

Set your hotel API key as an environment variable.

On Windows CMD:

```cmd
set HOTEL_API_KEY=your_api_key
```

Do not upload API keys, passwords, or other sensitive credentials to GitHub.

### 5. Run the application

```bash
python hotel_bot.py
```

## How It Works

The system communicates with the hotel management API to retrieve room information, booking details, and hotel events.

Based on the received information, different modules coordinate room assignments, housekeeping operations, guest requests, maintenance activities, and inspection requirements.

The objective is to reduce manual intervention, improve operational efficiency, and provide a smoother guest experience.

## Future Improvements

- Real-time monitoring dashboard.
- Automated WhatsApp notifications.
- Advanced scheduling and task prioritization.
- Detailed operational reports and analytics.
- Improved error handling and logging.

## Author

**Sanket Khandagale**

GitHub: [sanketKhandagale](https://github.com/sanketKhandagale)

---

*Developed as a hotel operations automation project using Python and REST API integration.*
