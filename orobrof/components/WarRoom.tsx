'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { GasStation } from './GasStation';
import { NeuralBattlefield, SimulationState } from './NeuralBattlefield';
import { Terminal } from './Terminal';
import OperationsGrid from './OperationsGrid';
import ScanInputPanel from './ScanInputPanel';
import { useOuroborosSocket } from '@/hooks/useOuroborosSocket';

interface TerminalLog {
    id: string;
    message: string;
    type: 'CRITICAL' | 'SUCCESS' | 'INFO' | 'MINT';
    timestamp: number;
}

export function WarRoom() {
    const { events, isConnected } = useOuroborosSocket();
    const [gasBalance, setGasBalance] = useState(10000);
    const [terminalLogs, setTerminalLogs] = useState<TerminalLog[]>([]);
    const [simulationState, setSimulationState] = useState<SimulationState>('IDLE');

    // Handle automatic events from the socket
    useEffect(() => {
        if (events.length === 0) return;

        const latestEvent = events[events.length - 1];

        // Convert event to terminal log
        let logType: TerminalLog['type'] = 'INFO';
        let message = latestEvent.payload;

        switch (latestEvent.type) {
            case 'ATTACK':
                logType = 'CRITICAL';
                message = `ATTACK DETECTED: ${latestEvent.payload}`;
                if (latestEvent.gasConsumed) {
                    setGasBalance(prev => Math.max(0, prev - latestEvent.gasConsumed!));
                    message += ` | Gas consumed: ${latestEvent.gasConsumed} WEIL`;
                }
                break;
            case 'DEFENSE':
                logType = 'SUCCESS';
                message = `DEFENSE ACTIVATED: ${latestEvent.payload}`;
                break;
            case 'MINT_PROOF':
                logType = 'MINT';
                message = `NFT MINTED: ${latestEvent.payload}`;
                break;
            case 'GAS_UPDATE':
                logType = 'INFO';
                message = latestEvent.payload;
                break;
        }

        const newLog: TerminalLog = {
            id: `${latestEvent.timestamp}-${Math.random()}`,
            message,
            type: logType,
            timestamp: latestEvent.timestamp,
        };

        setTerminalLogs(prev => [...prev, newLog]);
    }, [events]);

    // Timed sequence for manual attack simulation
    const handleSimulateAttack = () => {
        if (simulationState !== 'IDLE') return;

        // T=0s: ATTACK state
        setSimulationState('ATTACK');
        setGasBalance(prev => Math.max(0, prev - 50));
        addLog('CRITICAL', 'ATTACK DETECTED: Simulated SQL Injection');

        // T=2s: DEFENSE state
        setTimeout(() => {
            setSimulationState('DEFENSE');
            addLog('SUCCESS', 'COUNTER-MEASURES DEPLOYED: Blue Agent Patching');
        }, 2000);

        // T=4s: SECURED state
        setTimeout(() => {
            setSimulationState('SECURED');
            addLog('SUCCESS', 'SYSTEM IMMUNE: Target Successfully Secured');
        }, 4000);

        // T=6s: Return to IDLE
        setTimeout(() => {
            setSimulationState('IDLE');
            addLog('INFO', 'System Ready - Awaiting Next Simulation');
        }, 6000);
    };

    const addLog = (type: TerminalLog['type'], message: string) => {
        const newLog: TerminalLog = {
            id: `${Date.now()}-${Math.random()}`,
            message,
            type,
            timestamp: Date.now(),
        };
        setTerminalLogs(prev => [...prev, newLog]);
    };

    return (
        <div className="min-h-screen bg-background p-6">
            <div className="max-w-7xl mx-auto space-y-6">
                {/* Header */}
                <div className="text-center mb-8">
                    <h1
                        className="text-6xl font-bold mb-2"
                        style={{
                            textShadow: '0 0 10px rgba(216, 180, 254, 0.8), 0 0 20px rgba(167, 139, 250, 0.6), 0 0 30px rgba(124, 58, 237, 0.4)'
                        }}
                    >
                        PROJECT OUROBOROS
                    </h1>
                    <p className="text-glow/60 text-lg">The War Room</p>
                    <motion.div
                        className="mt-2 text-sm font-mono"
                        animate={{
                            opacity: [0.5, 1, 0.5]
                        }}
                        transition={{
                            duration: 2,
                            repeat: Infinity,
                            ease: "easeInOut"
                        }}
                    >
                        <span className={`
              ${simulationState === 'IDLE' ? 'text-gray-500' : ''}
              ${simulationState === 'ATTACK' ? 'text-danger' : ''}
              ${simulationState === 'DEFENSE' ? 'text-primary' : ''}
              ${simulationState === 'SECURED' ? 'text-success' : ''}
            `}>
                            STATUS: {simulationState}
                        </span>
                    </motion.div>
                </div>

                {/* Gas Station */}
                <GasStation gasBalance={gasBalance} />

                {/* URL Input Panel */}
                <ScanInputPanel onScanStart={handleSimulateAttack} />

                {/* Main Grid */}
                <div className="grid lg:grid-cols-2 gap-6">
                    {/* Neural Battlefield */}
                    <div className="lg:col-span-2">
                        <NeuralBattlefield
                            onSimulateAttack={handleSimulateAttack}
                            simulationState={simulationState}
                        />
                    </div>

                    {/* Terminal */}
                    <div className="lg:col-span-2">
                        <Terminal logs={terminalLogs} />
                    </div>

                    {/* Operations Grid */}
                    <div className="mt-12 mb-20 lg:col-span-2">
                        <OperationsGrid />
                    </div>
                </div>

                {/* Footer Status */}
                <div className="text-center text-sm text-glow/40">
                    <p>
                        System Status:{' '}
                        <span className={isConnected ? 'text-success' : 'text-danger'}>
                            {isConnected ? 'CONNECTED' : 'DISCONNECTED'}
                        </span>
                    </p>
                </div>
            </div>
        </div>
    );
}
