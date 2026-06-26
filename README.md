<div align="center">

# 🏠 CheckMyStay

### Automated Student Hostel Allocation Portal

[![Live Demo](https://img.shields.io/badge/🌐_Live_Demo-checkmystay.vercel.app-blue?style=for-the-badge)](https://checkmystay.vercel.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![React](https://img.shields.io/badge/React-Vite-61DAFB?style=for-the-badge&logo=react)](https://vitejs.dev/)
[![Flask](https://img.shields.io/badge/Backend-Flask-000000?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/)
[![Supabase](https://img.shields.io/badge/Database-Supabase-3ECF8E?style=for-the-badge&logo=supabase)](https://supabase.com/)

*Streamline, verify, and predict student hostel allocations — from raw institutional data to real-time probability scores.*

</div>

---

## 📌 Overview

Institutional hostel allocation often relies on scattered spreadsheets and manual ledger cross-referencing. **CheckMyStay** automates this entire pipeline — from parsing raw institutional result data to predicting room allocation chances **before** official lists are even released.

> Built to eliminate allocation chaos, one `EnrollNo` at a time.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🔑 **Robust Key Mapping** | Uses `EnrollNo` as the immutable primary key across all datasets to prevent mismatching |
| 🧹 **Fault-Tolerant Matching** | Space-insensitive string cleaning pipelines to resolve formatting anomalies in names |
| 📊 **Predictive Cutoffs** | Runs historical trends against current batches for real-time allocation probability scores |
| ⚡ **Fast UI** | React + Vite frontend for a snappy, responsive experience |
| 🔒 **Secure Backend** | Supabase PostgreSQL with auth, storage, and real-time sync |

---

## 🛠️ Tech Stack

<div align="center">

| Layer | Technology |
|---|---|
| **Frontend** | React (Vite), TypeScript, Tailwind CSS |
| **Backend** | Flask (Python) |
| **Database** | Supabase (PostgreSQL) |
| **Deployment** | Vercel |

</div>

---

## 🚀 Local Development Setup

### Prerequisites

Before you begin, ensure you have the following installed:

- **Node.js** v18+
- **Python** v3.10+
- A configured [Supabase](https://supabase.com/) instance

> **Note:** Supabase PostgreSQL tables must be set up to accept structured output from the processing engine. The mapping script links student academic metrics strictly via the `EnrollNo` identifier.

---

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the `/backend` root:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_or_service_role_key
```

Run the server:

```bash
python app.py
```

---

### 2. Frontend Setup

```bash
cd frontend
npm install
```

Create a `.env` file in the `/frontend` root:

```env
VITE_API_URL=http://localhost:5000
```

Start the development server:

```bash
npm run dev
```

---

## 🤝 Contributing

CheckMyStay is transitioning into a fully open-source tool. Whether you want to optimize parsing pipelines, build better visualization dashboards, or tweak the prediction logic — contributions are welcome!

1. **Fork** the repository
2. **Create** your feature branch
   ```bash
   git checkout -b feature/AmazingFeature
   ```
3. **Commit** your changes
   ```bash
   git commit -m 'Add tracking enhancements'
   ```
4. **Push** to the branch
   ```bash
   git push origin feature/AmazingFeature
   ```
5. **Open** a Pull Request

---

## 📄 License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for details.

---

<div align="center">

Made with ❤️ for students tired of refreshing allocation portals

⭐ **Star this repo if CheckMyStay saved your sanity!**

</div>
