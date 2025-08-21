# 📱 WhatsApp Attendance Bot

A powerful and intelligent WhatsApp bot built with FastAPI that automates attendance tracking for teams. The bot supports real-time attendance updates, smart parsing, and provides comprehensive daily summaries.

## ✨ Features

### 🔄 Smart Attendance Management
- **Real-time Updates**: Update attendance anytime during the day
- **Intelligent Parsing**: Supports multiple input formats
- **Latest Write Wins**: Automatically updates existing records for the same day
- **No Time Restrictions**: Mark attendance at any time

### 📊 Enhanced Reporting
- **Detailed Confirmations**: Shows exactly what was updated and current status
- **Daily Summaries**: Comprehensive 5:30 PM reports with statistics
- **Complete Visibility**: Track IN/OUT times, incomplete records, and absences

### 💬 Flexible Input Formats
```
✅ kishan 10 in
✅ kishan - 10 - in  
✅ kishan - 10 - in, sanat - 9:30 - in, kishan - 16 - out
```

## 🚀 Demo

### Input Example:
```
kishan - 10 - in, sanat - 9:30 - in
```

### Bot Response:
```
✅ Attendance Updated Successfully!

📝 Updates Made:
- Kishan → IN at 10:00
- Sanat → IN at 09:30

📊 Current Status for Today:
👤 Kishan - IN: 10:00 | OUT: Not marked
👤 Sanat - IN: 09:30 | OUT: Not marked
```

### Daily Summary (5:30 PM):
```
📊 DAILY ATTENDANCE SUMMARY
📅 Date: 2024-XX-XX  
👥 Total Records: 3
━━━━━━━━━━━━━━━━━━━━━━━━

✅ COMPLETE RECORDS:
  • Kishan: 09:00 → 17:00
  • Sanat: 08:30 → 16:30

⚠️ INCOMPLETE RECORDS:  
  • Rahul: IN 10:00 | OUT ❓

❌ ABSENT:
  • Akshay

📈 STATISTICS:
  • Present: 3
  • Absent: 1  
  • Complete Records: 2
  • Incomplete: 1
━━━━━━━━━━━━━━━━━━━━━━━━
📱 End of Daily Summary
```

## 🛠️ Tech Stack

- **Backend**: FastAPI
- **Database**: MongoDB (with PyMongo)
- **Scheduler**: APScheduler (for automated daily summaries)
- **WhatsApp Integration**: Meta Business API
- **Deployment**: Render
- **Timezone**: PyTZ for IST timezone handling

## 📋 Requirements

```txt
fastapi
uvicorn
pymongo
python-dotenv
requests
apscheduler
pytz
pydantic
```

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/whatsapp-attendance-bot.git
cd whatsapp-attendance-bot
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file:
```env
MONGODB_URI=your_mongodb_connection_string
WHATSAPP_ACCESS_TOKEN=your_whatsapp_access_token
WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
VERIFY_TOKEN=your_webhook_verify_token
PORT=8000
```

### 4. WhatsApp Business API Setup

#### Prerequisites:
- **Meta Business Account**: [business.facebook.com](https://business.facebook.com)
- **Meta Developer Account**: [developers.facebook.com](https://developers.facebook.com)

#### Steps:
1. **Create a Meta Business Account**
   - Go to [Meta Business](https://business.facebook.com)
   - Set up your business profile

2. **Create a Meta App**
   - Visit [Meta Developers](https://developers.facebook.com)
   - Create a new app with WhatsApp Business API

3. **Configure WhatsApp Business API**
   - Add WhatsApp product to your app
   - Set up phone number and get access token
   - Configure webhook URL: `https://your-domain.com/webhook`

4. **Webhook Configuration**
   - Set webhook URL in Meta Developer Console
   - Use your `VERIFY_TOKEN` for verification
   - Subscribe to message events

### 5. Run the Application
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## 🌐 Deployment

### Render Deployment
1. Connect your GitHub repository to Render
2. Set environment variables in Render dashboard
3. Deploy with Python environment
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

## 📝 Usage

### Basic Commands
- **Mark IN**: `john - 9 - in` or `john 9 in`
- **Mark OUT**: `john - 17 - out` or `john 17 out`
- **Multiple Updates**: `john - 9 - in, jane - 10 - in, john - 18 - out`

### Features
- ✅ **Same Day Updates**: Update existing records seamlessly
- ✅ **Smart Parsing**: Handles various input formats
- ✅ **Time Flexibility**: No restrictions on update timing
- ✅ **Automatic Summaries**: Daily reports at 5:30 PM IST
- ✅ **Status Tracking**: Complete visibility of attendance status

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   WhatsApp      │────▶│   FastAPI       │────▶│   MongoDB       │
│   Webhook       │     │   Backend       │     │   Database      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │   APScheduler   │
                        │   (Daily        │
                        │   Summaries)    │
                        └─────────────────┘
```

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 Links

- **Meta Business Setup**: [business.facebook.com](https://business.facebook.com)
- **Meta Developers Console**: [developers.facebook.com](https://developers.facebook.com)
- **WhatsApp Business API Docs**: [developers.facebook.com/docs/whatsapp](https://developers.facebook.com/docs/whatsapp)

---

### ⭐ If this project helped you, please give it a star!

## 🐛 Issues & Support

If you encounter any issues or have questions:
1. Check existing [Issues](https://github.com/yourusername/whatsapp-attendance-bot/issues)
2. Create a new issue with detailed description
3. Include error logs and environment details

---

**Made in India 🇮🇳 | Deployed on Render 🚀**
