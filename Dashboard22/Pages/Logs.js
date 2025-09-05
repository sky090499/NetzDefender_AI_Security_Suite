import React, { useState, useEffect } from 'react';
import { LogEntry } from '@/entities/all';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { Download, ListFilter } from 'lucide-react';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { motion } from 'framer-motion';

export default function LogsPage() {
    const [logs, setLogs] = useState([]);
    const [filter, setFilter] = useState('All');

    useEffect(() => {
        async function loadLogs() {
            const data = await LogEntry.list('-created_date');
            setLogs(data);
        }
        loadLogs();
    }, []);

    const filteredLogs = logs.filter(log => filter === 'All' || log.category === filter);

    return (
        <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
        >
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6 gap-4">
                <h2 className="text-2xl font-semibold">Logs &amp; Verlauf</h2>
                <div className="flex items-center gap-4">
                     <Select onValueChange={setFilter} defaultValue="All">
                        <SelectTrigger className="w-[200px] bg-gray-800 border-gray-600">
                            <ListFilter className="h-4 w-4 mr-2" />
                            <SelectValue placeholder="Filter..." />
                        </SelectTrigger>
                        <SelectContent className="bg-gray-800 border-gray-600 text-white">
                            <SelectItem value="All">Alle Kategorien</SelectItem>
                            <SelectItem value="System">System</SelectItem>
                            <SelectItem value="Device">Geräte</SelectItem>
                            <SelectItem value="Threat">Bedrohungen</SelectItem>
                            <SelectItem value="Firewall">Firewall</SelectItem>
                            <SelectItem value="User">Benutzeraktivität</SelectItem>
                            <SelectItem value="Automation">Automatisierungen</SelectItem>
                        </SelectContent>
                    </Select>
                    <Button variant="outline" className="border-gray-600 hover:bg-gray-700">
                        <Download className="h-4 w-4 mr-2" />
                        Exportieren
                    </Button>
                </div>
            </div>
            <div className="bg-gray-800 rounded-2xl border border-gray-700/50 overflow-hidden">
                <Table>
                    <TableHeader>
                        <TableRow className="border-gray-700 hover:bg-gray-800">
                            <TableHead className="text-gray-400">Zeitstempel</TableHead>
                            <TableHead className="text-gray-400">Kategorie</TableHead>
                            <TableHead className="text-gray-400">Nachricht</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {filteredLogs.map((log) => (
                            <TableRow key={log.id} className="border-gray-700/50">
                                <TableCell className="text-gray-400">{new Date(log.created_date).toLocaleString('de-DE')}</TableCell>
                                <TableCell><span className="font-mono text-sm">{log.category}</span></TableCell>
                                <TableCell className="font-mono text-sm">{log.message}</TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </div>
        </motion.div>
    );
}