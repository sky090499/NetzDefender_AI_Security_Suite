import React, { useState, useEffect } from 'react';
import { Device } from '@/entities/all';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { MoreHorizontal, Wifi, WifiOff } from 'lucide-react';
import { motion } from 'framer-motion';

export default function GeraetePage() {
    const [devices, setDevices] = useState([]);

    useEffect(() => {
        async function loadDevices() {
            const data = await Device.list();
            setDevices(data);
        }
        loadDevices();
    }, []);

    return (
        <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="bg-gray-800 rounded-2xl border border-gray-700/50 overflow-hidden"
        >
            <TableHeader className="p-6">
                <h2 className="text-xl font-semibold">Alle Netzwerkgeräte ({devices.length})</h2>
            </TableHeader>
            <Table>
                <TableHeader>
                    <TableRow className="border-gray-700 hover:bg-gray-800">
                        <TableHead className="text-gray-400">Status</TableHead>
                        <TableHead className="text-gray-400">Hostname</TableHead>
                        <TableHead className="text-gray-400">IP-Adresse</TableHead>
                        <TableHead className="text-gray-400">MAC-Adresse</TableHead>
                        <TableHead className="text-gray-400">Offene Ports</TableHead>
                        <TableHead className="text-gray-400 text-right">Aktionen</TableHead>
                    </TableRow>
                </TableHeader>
                <TableBody>
                    {devices.map((device, index) => (
                        <motion.tr 
                            key={device.id} 
                            className="border-gray-700/50"
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: index * 0.05 }}
                        >
                            <TableCell>
                                <Badge variant={device.status === 'Online' ? 'default' : 'destructive'} className={`flex items-center gap-2 w-24 justify-center ${device.status === 'Online' ? 'bg-green-500/20 text-green-300 border-green-500/30' : 'bg-red-500/20 text-red-300 border-red-500/30'}`}>
                                    {device.status === 'Online' ? <Wifi className="h-4 w-4" /> : <WifiOff className="h-4 w-4" />}
                                    {device.status}
                                </Badge>
                            </TableCell>
                            <TableCell className="font-medium">{device.hostname}</TableCell>
                            <TableCell>{device.ip_address}</TableCell>
                            <TableCell className="text-gray-400">{device.mac_address}</TableCell>
                            <TableCell>
                                <div className="flex gap-1">
                                    {device.open_ports?.slice(0, 3).map(port => (
                                        <Badge key={port} variant="secondary" className="bg-gray-700 text-gray-300">{port}</Badge>
                                    ))}
                                    {device.open_ports?.length > 3 && (
                                        <Badge variant="secondary" className="bg-gray-700 text-gray-300">+{device.open_ports.length - 3}</Badge>
                                    )}
                                </div>
                            </TableCell>
                            <TableCell className="text-right">
                                <Button variant="ghost" size="icon" className="hover:bg-gray-700">
                                    <MoreHorizontal className="h-4 w-4" />
                                </Button>
                            </TableCell>
                        </motion.tr>
                    ))}
                </TableBody>
            </Table>
        </motion.div>
    );
}