import React, { useState, useEffect } from 'react';
import { FirewallRule } from '@/entities/all';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Plus, Pencil, Trash2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function FirewallPage() {
    const [rules, setRules] = useState([]);

    useEffect(() => {
        async function loadRules() {
            const data = await FirewallRule.list();
            setRules(data);
        }
        loadRules();
    }, []);

    return (
        <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
        >
            <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-semibold">Firewall-Regeln ({rules.length})</h2>
                <Button className="bg-teal-500 hover:bg-teal-600 text-white">
                    <Plus className="h-4 w-4 mr-2" />
                    Neue Regel
                </Button>
            </div>
            <div className="bg-gray-800 rounded-2xl border border-gray-700/50 overflow-hidden">
                <Table>
                    <TableHeader>
                        <TableRow className="border-gray-700 hover:bg-gray-800">
                            <TableHead className="text-gray-400">Regelname</TableHead>
                            <TableHead className="text-gray-400">Quelle</TableHead>
                            <TableHead className="text-gray-400">Ziel</TableHead>
                            <TableHead className="text-gray-400">Status</TableHead>
                            <TableHead className="text-gray-400 text-right">Aktionen</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {rules.map((rule) => (
                            <TableRow key={rule.id} className="border-gray-700/50">
                                <TableCell className="font-medium">{rule.name}</TableCell>
                                <TableCell>{rule.source}</TableCell>
                                <TableCell>{rule.destination}</TableCell>
                                <TableCell>
                                    <Badge className={rule.action === 'Allow' ? 'bg-green-500/20 text-green-300' : 'bg-red-500/20 text-red-300'}>
                                        {rule.action === 'Allow' ? 'Erlaubt' : 'Blockiert'}
                                    </Badge>
                                </TableCell>
                                <TableCell className="text-right space-x-2">
                                    <Button variant="ghost" size="icon" className="hover:bg-gray-700 text-gray-400 hover:text-white">
                                        <Pencil className="h-4 w-4" />
                                    </Button>
                                    <Button variant="ghost" size="icon" className="hover:bg-gray-700 text-gray-400 hover:text-red-400">
                                        <Trash2 className="h-4 w-4" />
                                    </Button>
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </div>
        </motion.div>
    );
}