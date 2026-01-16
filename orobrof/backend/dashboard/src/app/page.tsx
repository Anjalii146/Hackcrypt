'use client';

import { useEffect, useState } from 'react';
import StatusHeader from '../components/StatusHeader';
import RedAgentTerminal from '../components/RedAgentTerminal';
import BlueAgentTerminal from '../components/BlueAgentTerminal';
import CodeDiffViewer from '../components/CodeDiffViewer';
import BlockchainExplorer from '../components/BlockchainExplorer';

export default function Dashboard() {
    const [isConnected, setIsConnected] = useState(false);
    const [systemState, setSystemState] = useState('MONITORING');
    const [redLogs, setRedLogs] = useState<string[]>([]);
    const [blueLogs, setBlueLogs] = useState<string[]>([]);
    const [vulnerableCode, setVulnerableCode] = useState('');
    const [patchedCode, setPatchedCode] = useState('');
    const [blockchainEvents, setBlockchainEvents] = useState<any[]>([]);

    // HTTP Polling instead of WebSocket (guaranteed to work)
    useEffect(() => {
        const pollStatus = async () => {
            try {
                const response = await fetch('http://localhost:8080/status');
                if (response.ok) {
                    const data = await response.json();
                    setIsConnected(true);

                    // Update state from polling data
                    if (data.state) setSystemState(data.state);
                    if (data.red_logs) setRedLogs(prev => [...prev, ...data.red_logs]);
                    if (data.blue_logs) setBlueLogs(prev => [...prev, ...data.blue_logs]);
                    if (data.vulnerable_code) setVulnerableCode(data.vulnerable_code);
                    if (data.patched_code) setPatchedCode(data.patched_code);
                    if (data.blockchain_events) setBlockchainEvents(prev => [...prev, ...data.blockchain_events]);
                } else {
                    setIsConnected(false);
                }
            } catch (error) {
                setIsConnected(false);
                console.log('Polling failed, will retry...');
            }
        };

        // Poll every 2 seconds
        const interval = setInterval(pollStatus, 2000);
        pollStatus(); // Initial poll

        return () => clearInterval(interval);
    }, []);

    return (
        <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 text-white p-6">
            <StatusHeader state={systemState} isConnected={isConnected} />

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
                <RedAgentTerminal logs={redLogs} />
                <BlueAgentTerminal logs={blueLogs} />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
                <CodeDiffViewer
                    vulnerableCode={vulnerableCode}
                    patchedCode={patchedCode}
                />
                <BlockchainExplorer events={blockchainEvents} />
            </div>
        </div>
    );
}
