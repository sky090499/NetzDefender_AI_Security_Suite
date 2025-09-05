import React, { useState, useEffect } from 'react';
import { Device } from '@/entities/all';
import { ArrowDown, ArrowUp } from 'lucide-react';

const TopTraffic = ({ title, type }) => {
    const [topItems, setTopItems] = useState([]);

    useEffect(() => {
        async function fetchData() {
            const devices = await Device.list();
            if (type === 'devices') {
                const sorted = devices.sort((a,b) => (b.traffic_in + b.traffic_out) - (a.traffic_in + a.traffic_out));
                setTopItems(sorted.slice(0, 5));
            } else {
                // Mock data for ports
                setTopItems([
                    { name: '443 (HTTPS)', value: '3.2 TB' },
                    { name: '80 (HTTP)', value: '1.1 TB' },
                    { name: '53 (DNS)', value: '876 GB' },
                    { name: '22 (SSH)', value: '450 GB' },
                    { name: '3389 (RDP)', value: '210 GB' },
                ]);
            }
        }
        fetchData();
    }, [type]);


  return (
    <div className="bg-gray-800 p-6 rounded-2xl border border-gray-700/50 h-full">
      <h3 className="text-xl font-semibold mb-4">{title}</h3>
      <ul className="space-y-3">
        {topItems.map((item, index) => (
          <li key={index} className="flex justify-between items-center text-sm p-2 rounded-md hover:bg-gray-700/50">
            <span className="font-medium">{type === 'devices' ? item.hostname : item.name}</span>
            {type === 'devices' ? (
                <div className="flex items-center gap-3 text-xs">
                    <span className="flex items-center gap-1 text-red-400"><ArrowUp size={14}/> {(item.traffic_out / 1024).toFixed(1)} GB</span>
                    <span className="flex items-center gap-1 text-green-400"><ArrowDown size={14}/> {(item.traffic_in / 1024).toFixed(1)} GB</span>
                </div>
            ) : (
                <span className="font-mono text-gray-300">{item.value}</span>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
};

export default TopTraffic;