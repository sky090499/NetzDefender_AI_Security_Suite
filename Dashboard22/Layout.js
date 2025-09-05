import React from "react";
import { Link, useLocation } from "react-router-dom";
import { createPageUrl } from "@/utils";
import { LayoutDashboard, Shield, HardDrive, FileText, Settings, GanttChartSquare, LogOut, Bell, Menu } from "lucide-react";

const navigationItems = [
  { title: "Übersicht", url: createPageUrl("Dashboard"), icon: LayoutDashboard },
  { title: "Netzwerkgeräte", url: createPageUrl("Geraete"), icon: HardDrive },
  { title: "Bedrohungen", url: createPageUrl("Bedrohungen"), icon: Shield },
  { title: "Firewall", url: createPageUrl("Firewall"), icon: GanttChartSquare },
  { title: "Logs", url: createPageUrl("Logs"), icon: FileText },
];

const bottomNavItems = [
    { title: "Einstellungen", url: createPageUrl("Einstellungen"), icon: Settings },
];

export default function Layout({ children, currentPageName }) {
  const location = useLocation();

  return (
    <>
      <style>{`
        .leaflet-container {
          height: 100%;
          width: 100%;
          border-radius: 1rem;
          z-index: 1;
        }
        .leaflet-control-attribution, .leaflet-control-zoom {
          display: none;
        }
      `}</style>
      <div className="flex h-screen bg-gray-900 text-gray-200 font-sans">
        {/* Sidebar */}
        <aside className="w-64 flex-shrink-0 bg-gray-800/50 hidden md:flex flex-col">
          <div className="h-20 flex items-center px-6 border-b border-gray-700">
            <GanttChartSquare className="h-8 w-8 text-teal-400" />
            <span className="ml-3 text-xl font-bold">SecuraNet</span>
          </div>
          <nav className="flex-1 px-4 py-4 space-y-2">
            {navigationItems.map((item) => (
              <Link
                key={item.title}
                to={item.url}
                className={`flex items-center px-4 py-2.5 text-sm font-medium rounded-lg transition-colors duration-200 ${
                  location.pathname === item.url
                    ? "bg-teal-500/20 text-teal-300"
                    : "hover:bg-gray-700/50 hover:text-gray-100"
                }`}
              >
                <item.icon className="h-5 w-5 mr-3" />
                {item.title}
              </Link>
            ))}
          </nav>
          <div className="px-4 py-4 border-t border-gray-700">
               {bottomNavItems.map((item) => (
              <Link
                key={item.title}
                to={item.url}
                className={`flex items-center px-4 py-2.5 text-sm font-medium rounded-lg transition-colors duration-200 ${
                  location.pathname === item.url
                    ? "bg-teal-500/20 text-teal-300"
                    : "hover:bg-gray-700/50 hover:text-gray-100"
                }`}
              >
                <item.icon className="h-5 w-5 mr-3" />
                {item.title}
              </Link>
            ))}
          </div>
        </aside>

        {/* Main Content */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <header className="h-20 flex-shrink-0 bg-gray-800/50 border-b border-gray-700 flex items-center justify-between px-6">
            <div className="flex items-center">
              <button className="md:hidden mr-4 p-2 rounded-md hover:bg-gray-700">
                  <Menu className="h-6 w-6"/>
              </button>
              <h1 className="text-2xl font-semibold">{currentPageName}</h1>
            </div>
            <div className="flex items-center space-x-5">
              <button className="p-2 rounded-full hover:bg-gray-700/50 relative">
                <Bell className="h-6 w-6" />
                <span className="absolute top-1.5 right-1.5 h-2.5 w-2.5 bg-red-500 rounded-full border-2 border-gray-800"></span>
              </button>
              <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-full bg-gradient-to-br from-teal-400 to-blue-500 flex items-center justify-center font-bold">
                      A
                  </div>
                  <div className="hidden md:block">
                      <p className="font-semibold text-sm">Admin</p>
                      <p className="text-xs text-gray-400">admin@securanet.de</p>
                  </div>
              </div>
              <button className="p-2 rounded-full hover:bg-gray-700/50">
                  <LogOut className="h-6 w-6 text-gray-400 hover:text-white" />
              </button>
            </div>
          </header>
          
          {/* Page Content */}
          <main className="flex-1 overflow-y-auto p-6 lg:p-8">
              <div className="max-w-8xl mx-auto">
                  {children}
              </div>
          </main>
        </div>
      </div>
    </>
  );
}