from admin_dashboard_api import AdminDashboardAPI

if __name__ == "__main__":
    # Erstelle und starte den Server
    app = AdminDashboardAPI()
    app.run(host='0.0.0.0', port=5000, debug=True)
