import React, { useState, useEffect } from 'react';
import { Threat } from '@/entities/all';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { motion } from 'framer-motion';
import ThreatMap from '../components/threats/ThreatMap';

const riskColors = {
    Low: 'bg-blue-500/20 text-blue-300 border-blue-500/30',
    Medium: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
    High: 'bg-red-500/20 text-red-300 border-red-500/30',
};

const typeColors = {
    Portscan: '#3B82F6',
    DDOS: '#EF4444',
    Malware: '#E11D48',
    'Brute Force': '#F59E0B',
    'SQL Injection': '#8B5CF6',
};

export default function BedrohungenPage() {
    const [threats, setThreats] = useState([]);
    const [threatDistribution, setThreatDistribution] = useState([]);

    useEffect(() => {
        async function loadThreats() {
            const data = await Threat.list();
            setThreats(data);

            const distribution = data.reduce((acc, threat) => {
                const type = threat.type;
                const existing = acc.find(item => item.name === type);
                if (existing) {
                    existing.value += 1;
                } else {
                    acc.push({ name: type, value: 1 });
                }
                return acc;
            }, []);
            setThreatDistribution(distribution);
        }
        loadThreats();
    }, []);

    return (
        <div className="space-y-8">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <div className="lg:col-span-2">
                    <ThreatMap />
                </div>
                 <motion.div
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ duration: 0.5, delay: 0.1 }}
                    className="bg-gray-800 rounded-2xl border border-gray-700/50 p-6 flex flex-col items-center"
                >
                    <h2 className="text-xl font-semibold mb-4">Angriffstypen-Statistik</h2>
                    <div style={{ width: '100%', height: 280 }}>
                        <ResponsiveContainer>
                            <PieChart>
                                <Pie data={threatDistribution} cx="50%" cy="50%" innerRadius={60} outerRadius={100} fill="#8884d8" paddingAngle={5} dataKey="value">
                                    {threatDistribution.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={typeColors[entry.name]} />
                                    ))}
                                </Pie>
                                <Tooltip contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '0.5rem' }}/>
                                <Legend />
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                </motion.div>
            </div>
            
            <motion.div 
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: 0.2 }}
                className="bg-gray-800 rounded-2xl border border-gray-700/50 overflow-hidden"
            >
                <TableHeader className="p-6 border-b border-gray-700/50">
                    <h2 className="text-xl font-semibold">Alle Bedrohungs-Events</h2>
                </TableHeader>
                <Table>
                    <TableHeader>
                        <TableRow className="border-gray-700 hover:bg-gray-800">
                            <TableHead className="text-gray-400">Zeitstempel</TableHead>
                            <TableHead className="text-gray-400">Quelle</TableHead>
                            <TableHead className="text-gray-400">Art</TableHead>
                            <TableHead className="text-gray-400">Risiko</TableHead>
                            <TableHead className="text-gray-400">Status</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {threats.map((threat) => (
                            <TableRow key={threat.id} className="border-gray-700/50">
                                <TableCell className="text-gray-400">{new Date(threat.created_date).toLocaleString('de-DE')}</TableCell>
                                <TableCell className="font-medium">{threat.source}</TableCell>
                                <TableCell>{threat.type}</TableCell>
                                <TableCell>
                                    <Badge className={riskColors[threat.risk_level]}>{threat.risk_level}</Badge>
                                </TableCell>
                                 <TableCell>
                                    <Badge variant="outline" className="border-gray-600">{threat.action_taken}</Badge>
                                 </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </motion.div>
        </div>
    );
}