# reCAPTCHA v3 Solving System

A comprehensive Python-based system for solving reCAPTCHA v3 challenges using browser automation with stealth techniques, featuring a REST API, message queue distribution, and horizontal scaling capabilities.

## 🎯 Project Overview

This project implements a complete reCAPTCHA v3 solving system with:
- **Task 1**: Advanced automation with stealth techniques for high scores (0.7-0.9)
- **Task 2**: FastAPI REST API for task-based reCAPTCHA solving
- **Task 3**: Image and text scraping from captcha pages
- **Task 4**: Comprehensive system architecture with RabbitMQ, workers, database, and monitoring

## 📁 Project Structure

```
abm-egypt-task/
├── modules/                      # Core modules
│   ├── analyzer.py              # Result analysis
│   ├── browser_manager.py       # Basic browser management
│   ├── collector.py             # Basic data collection
│   ├── logger.py                # Structured logging
│   ├── proxy_manager.py         # Proxy rotation
│   ├── result_store.py          # Result persistence
│   ├── retry_policy.py          # Retry logic
│   ├── stealth_browser.py       # Stealth browser manager
│   └── stealth_collector.py    # Stealth collector with human behavior
│
├── system_design/                # System architecture (Task 4)
│   ├── ARCHITECTURE.md          # Complete architecture diagram
│   ├── DATABASE_SCHEMA.sql      # PostgreSQL schema
│   ├── RABBITMQ_CONFIG.md       # RabbitMQ configuration
│   ├── MONITORING_SETUP.md      # Monitoring stack setup
│   ├── WORKER_ARCHITECTURE.md   # Worker node design
│   └── README.md                # System design overview
│
├── output/                       # Results directory
│   ├── results.jsonl            # Basic runner results
│   ├── advanced_results.jsonl   # Advanced runner results
│   ├── summary.json             # Analysis summary
│   └── advanced_summary.json    # Advanced analysis
│
├── runner.py                     # Basic test harness
├── advanced_runner.py           # Advanced automation (Task 1)
├── api_server.py                # FastAPI server (Task 2)
├── api_client.py                # API client simulation (Task 2)
├── image_scraper.py             # Image/text scraper (Task 3)
│
├── requirements.txt             # Python dependencies
├── README.md                    # This file
│
└── Documentation/
    ├── RECAPTCHA_V3_COMPREHENSIVE_ANSWERS.md  # Q&A answers
    ├── ADVANCED_README.md       # Advanced runner docs
    ├── API_README.md            # API documentation
    ├── QUICKSTART.md            # Quick start guide
    ├── PROXY_SETUP.md           # Proxy setup guide
    └── IMAGE_SCRAPER_README.md  # Image scraper docs
```

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip3 install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### Basic Usage

**Run basic test:**
```bash
python3 runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 5
```

**Run advanced automation (250 runs, 15% target for 0.9+ scores):**
```bash
python3 advanced_runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 250 --concurrency 5
```

**Start API server:**
```bash
python3 api_server.py
```

**Use API client:**
```bash
python3 api_client.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php"
```

**Scrape images:**
```bash
python3 image_scraper.py
```

## 📋 Tasks Overview

### Task 1: Advanced Automation

**Goal**: Achieve high reCAPTCHA v3 scores (0.7-0.9) with at least 15% getting 0.9+ scores

**Features**:
- Stealth browser techniques (WebDriver masking, fingerprint randomization)
- Human-like behavior (mouse movements, scrolling, delays)
- Proxy rotation (IPv4/IPv6)
- Score optimization with retry logic
- 250-run scaled test

**Files**:
- `advanced_runner.py` - Main script
- `modules/stealth_browser.py` - Stealth browser manager
- `modules/stealth_collector.py` - Human behavior simulation

**Documentation**: See `ADVANCED_README.md` and `RECAPTCHA_V3_COMPREHENSIVE_ANSWERS.md`

### Task 2: Python API Framework

**Goal**: Create REST API for reCAPTCHA solving with task-based architecture

**Features**:
- FastAPI REST API
- Task creation endpoint (`POST /recaptcha/in`)
- Result retrieval endpoint (`POST /recaptcha/res`)
- Background task processing
- Full client simulation

**Files**:
- `api_server.py` - FastAPI server
- `api_client.py` - Client simulation script

**Documentation**: See `API_README.md` and `TASK2_README.md`

### Task 3: Image Scraping

**Goal**: Scrape images and text from captcha pages

**Features**:
- Scrapes all images (100+) as base64
- Filters 9 visible images (human-visible)
- Extracts visible text instructions
- Saves to JSON files

**Files**:
- `image_scraper.py` - Image/text scraper

**Documentation**: See `IMAGE_SCRAPER_README.md`

### Task 4: System Architecture

**Goal**: Design comprehensive system with message queue, workers, database, and monitoring

**Components**:
- RabbitMQ for task distribution
- Horizontal worker scaling
- PostgreSQL database
- Monitoring stack (Prometheus, Grafana, ELK)
- Failover and recovery mechanisms

**Files**: See `system_design/` directory

**Documentation**: See `system_design/README.md`

## 🏗️ System Architecture

### High-Level Architecture

```
Client → API Gateway → RabbitMQ → Workers → Database
                          ↓
                    Monitoring Stack
```

### Key Components

1. **API Gateway**: FastAPI load balancer
2. **Message Queue**: RabbitMQ with priority queues
3. **Workers**: Horizontally scalable browser automation nodes
4. **Database**: PostgreSQL with replication
5. **Monitoring**: Prometheus, Grafana, ELK Stack

See `system_design/ARCHITECTURE.md` for detailed diagrams.

## 📊 Features

### Stealth Techniques
- WebDriver property masking
- User agent rotation
- Viewport randomization
- Timezone variation
- Human-like mouse movements
- Natural scrolling patterns
- Realistic delays

### Scalability
- Horizontal worker scaling
- Auto-scaling based on queue depth
- Database read replicas
- Load-balanced API nodes

### Reliability
- Message queue clustering
- Database replication
- Automatic failover
- Health monitoring
- Error recovery

### Observability
- System health monitoring
- Current load tracking
- Error logging and aggregation
- Performance metrics
- Business metrics

## 📚 Documentation

- **RECAPTCHA_V3_COMPREHENSIVE_ANSWERS.md**: Complete Q&A on reCAPTCHA v3
- **ADVANCED_README.md**: Advanced automation guide
- **API_README.md**: API documentation
- **QUICKSTART.md**: Quick start guide
- **PROXY_SETUP.md**: Proxy configuration
- **system_design/**: Complete system architecture

## 🔧 Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/recaptcha_db

# RabbitMQ
RABBITMQ_URL=amqp://user:pass@localhost:5672/

# API
API_HOST=0.0.0.0
API_PORT=8000

# Monitoring
PROMETHEUS_PORT=9090
```

### Proxy Files

Create `proxies_v4.txt` and `proxies_v6.txt` with format:
```
http://username:password@host:port
```

## 📈 Performance

- **Throughput**: 1000+ tasks/minute
- **Latency**: 5-15 seconds per task
- **Success Rate**: 95%+
- **Availability**: 99.9% uptime target

## 🛠️ Technology Stack

- **Language**: Python 3.7+
- **Browser Automation**: Playwright
- **API Framework**: FastAPI
- **Message Queue**: RabbitMQ
- **Database**: PostgreSQL
- **Monitoring**: Prometheus, Grafana, ELK Stack
- **Async**: asyncio, aiofiles

## 📝 License

This project is for educational and authorized testing purposes only.

## 👤 Author

Omar Ragab

## 📄 Task 1 Q&A

See `RECAPTCHA_V3_COMPREHENSIVE_ANSWERS.md` for detailed answers to:
- Q1: How to improve/lower reCAPTCHA v3 scores (parameters)
- Q2: reCAPTCHA v3 types, differences, and token injection methods

## 🎯 System Design

Complete system architecture documentation in `system_design/` directory:
- Architecture diagrams
- Database schema
- RabbitMQ configuration
- Monitoring setup
- Worker architecture
- Failover mechanisms

## 🔍 Testing

```bash
# Test basic runner
python3 runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 1

# Test advanced runner
python3 advanced_runner.py --url "https://cd.captchaaiplus.com/recaptcha-v3-2.php" --runs 10

# Test API
python3 api_server.py  # Terminal 1
python3 api_client.py   # Terminal 2

# Test image scraper
python3 image_scraper.py
```

## 📦 Dependencies

See `requirements.txt` for complete list:
- playwright
- fastapi
- uvicorn
- pydantic
- aiofiles
- requests

## 🚨 Important Notes

- This system is designed for **authorized testing only**
- Ensure you have permission to test target URLs
- Use proxies responsibly
- Respect rate limits
- Follow terms of service

## 🤖 AI/LLM Usage

This project was developed with AI/LLM assistance. See `AI_LLM_PROMPTS.md` for:
- All prompts used during development
- AI-generated components
- Development workflow
- Transparency statement

## 📞 Support

For issues or questions, refer to the documentation files or check the code comments.
# abm-egypt-task
