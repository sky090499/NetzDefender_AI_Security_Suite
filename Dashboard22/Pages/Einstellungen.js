import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { motion } from 'framer-motion';

export default function EinstellungenPage() {
    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="max-w-2xl mx-auto space-y-8"
        >
            <Card className="bg-gray-800 border-gray-700/50 text-white">
                <CardHeader>
                    <CardTitle>Allgemeine Einstellungen</CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                    <div className="flex items-center justify-between p-4 rounded-lg bg-gray-700/50">
                        <Label htmlFor="test-mode" className="font-medium">Testmodus</Label>
                        <Switch id="test-mode" />
                    </div>
                     <div className="flex items-center justify-between">
                        <Label>Konfiguration</Label>
                        <div className="flex gap-2">
                             <Button variant="outline" className="border-gray-600 hover:bg-gray-700">Laden</Button>
                             <Button className="bg-teal-500 hover:bg-teal-600">Speichern</Button>
                        </div>
                    </div>
                </CardContent>
            </Card>

             <Card className="bg-gray-800 border-gray-700/50 text-white">
                <CardHeader>
                    <CardTitle>Benutzerverwaltung</CardTitle>
                </CardHeader>
                <CardContent>
                    <p className="text-gray-400">Hier können Sie Benutzerrollen und Passwörter verwalten.</p>
                    <Button className="mt-4">Benutzer verwalten</Button>
                </CardContent>
            </Card>
        </motion.div>
    );
}