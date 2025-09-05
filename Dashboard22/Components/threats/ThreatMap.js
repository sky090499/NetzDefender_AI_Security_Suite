import React from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import { Shield } from 'lucide-react';

const attackerIPs = [
  { ip: "203.0.113.45", position: [34.0522, -118.2437], city: "Los Angeles, USA", attempts: 45 },
  { ip: "198.51.100.89", position: [52.5200, 13.4050], city: "Berlin, Germany", attempts: 32 },
  { ip: "45.12.67.211", position: [35.6895, 139.6917], city: "Tokyo, Japan", attempts: 28 },
  { ip: "102.67.33.9", position: [55.7558, 37.6173], city: "Moscow, Russia", attempts: 19 },
  { ip: "189.21.88.15", position: [-23.5505, -46.6333], city: "São Paulo, Brazil", attempts: 11 },
];

const ThreatMap = () => {
  return (
    <div className="bg-gray-800 p-6 rounded-2xl border border-gray-700/50 h-full flex flex-col">
       <h3 className="text-xl font-semibold mb-4">Top Angreifer-IPs (Geo-Lokalisierung)</h3>
       <div className="flex-grow min-h-[300px] lg:min-h-0">
         <MapContainer center={[25, 10]} zoom={2} scrollWheelZoom={false}>
            <TileLayer
                url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                attribution={'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'}
            />
            {attackerIPs.map(attacker => (
                <Marker key={attacker.ip} position={attacker.position}>
                    <Popup>
                        <div className="text-black">
                            <p className="font-bold">{attacker.ip}</p>
                            <p>{attacker.city}</p>
                            <p>{attacker.attempts} Angriffsversuche</p>
                        </div>
                    </Popup>
                </Marker>
            ))}
        </MapContainer>
       </div>
    </div>
  );
};

export default ThreatMap;