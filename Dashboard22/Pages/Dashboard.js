import React from 'react';
import { ShieldAlert, BarChart3, Clock, AlertTriangle } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import StatCard from '../components/dashboard/StatCard';
import SystemStatus from '../Components/dashboard/SystemStatus.js';
import TopTraffic from '../components/dashboard/TopTraffic';

const liveTrafficData = [
  { time: '1m', Upload: 45, Download: 88 },
  { time: '45s', Upload: 55, Download: 95 },
  { time: '30s', Upload: 60, Download: 110 },
  { time: '15s', Upload: 52, Download: 98 },
  { time: 'Now', Upload: 75, Download: 125 },
];

export default function Dashboard() {
  return (
    <div className="space-y-8">
      {/* Top Row: Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard title="Datenverbrauch Heute" value="1.2 TB" icon={BarChart3} color="blue" />
          <StatCard title="Datenverbrauch Woche" value="8.9 TB" icon={BarChart3} color="blue" />
          <StatCard title="Intrusion Attempts" value="142" icon={ShieldAlert} color="red" details="21 heute"/>
          <StatCard title="KI-Vorhersage (24h)" value="~250 Angriffe" icon={AlertTriangle} color="yellow" details="Hohe Wahrscheinlichkeit"/>
      </div>
      
      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Traffic Graph */}
        <div className="lg:col-span-2 bg-gray-800 p-6 rounded-2xl border border-gray-700/50">
          <h3 className="text-xl font-semibold mb-4">Live Traffic (MBit/s)</h3>
          <div style={{ height: '350px' }}>
             <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={liveTrafficData} margin={{ top: 5, right: 20, left: -10, bottom: 5 }}>
                <defs>
                  <linearGradient id="colorDownload" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#34D399" stopOpacity={0.7}/>
                    <stop offset="95%" stopColor="#34D399" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="colorUpload" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#F87171" stopOpacity={0.7}/>
                    <stop offset="95%" stopColor="#F87171" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="time" stroke="#9CA3AF" fontSize={12} />
                <YAxis stroke="#9CA3AF" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '0.5rem' }}/>
                <Area type="monotone" dataKey="Download" stroke="#34D399" strokeWidth={2} fill="url(#colorDownload)" />
                <Area type="monotone" dataKey="Upload" stroke="#F87171" strokeWidth={2} fill="url(#colorUpload)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* System & Performance */}
        <div className="lg:col-span-1">
          <SystemStatus />
        </div>
      </div>

       {/* Bottom Row: Top Lists */}
       <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
           <TopTraffic title="Top 5 Geräte nach Traffic" type="devices" />
           <TopTraffic title="Top 5 genutzte Ports" type="ports" />
       </div>
    </div>
  );
}