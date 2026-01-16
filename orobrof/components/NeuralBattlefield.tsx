'use client';

import { motion, AnimatePresence } from 'framer-motion';
import { Shield, Skull, Target } from 'lucide-react';
import { useState, useEffect } from 'react';

export type SimulationState = 'IDLE' | 'ATTACK' | 'DEFENSE' | 'SECURED';

interface NeuralBattlefieldProps {
    onSimulateAttack: () => void;
    simulationState: SimulationState;
}

interface StatusBadge {
    text: string;
    color: string;
    blink?: boolean;
}

export function NeuralBattlefield({ onSimulateAttack, simulationState }: NeuralBattlefieldProps) {
    const [laserPosition, setLaserPosition] = useState(0); // 0 = Red->Target, 1 = Target->Blue

    useEffect(() => {
        if (simulationState === 'ATTACK') {
            setLaserPosition(0);
        } else if (simulationState === 'DEFENSE') {
            setLaserPosition(1);
        }
    }, [simulationState]);

    // Get status badge for each node based on simulation state
    const getRedAgentBadge = (): StatusBadge => {
        switch (simulationState) {
            case 'ATTACK':
                return { text: 'INJECTING...', color: 'text-danger', blink: true };
            default:
                return { text: 'IDLE', color: 'text-gray-500' };
        }
    };

    const getTargetBadge = (): StatusBadge => {
        switch (simulationState) {
            case 'ATTACK':
                return { text: 'COMPROMISED', color: 'text-danger', blink: false };
            case 'DEFENSE':
                return { text: 'SECURING', color: 'text-yellow-400', blink: false };
            case 'SECURED':
                return { text: 'IMMUNE', color: 'text-success', blink: false };
            default:
                return { text: 'IDLE', color: 'text-gray-500' };
        }
    };

    const getBlueAgentBadge = (): StatusBadge => {
        switch (simulationState) {
            case 'DEFENSE':
                return { text: 'PATCHING...', color: 'text-primary', blink: true };
            default:
                return { text: 'IDLE', color: 'text-gray-500' };
        }
    };

    const redBadge = getRedAgentBadge();
    const targetBadge = getTargetBadge();
    const blueBadge = getBlueAgentBadge();

    return (
        <div
            className="bg-panel/80 backdrop-blur-xl border border-primary/20 rounded-lg p-8 relative overflow-hidden"
            style={{
                background: 'linear-gradient(to bottom, rgba(15, 11, 30, 0.8), rgba(3, 0, 20, 0.9))',
                boxShadow: '0 0 15px rgba(124, 58, 237, 0.5), inset 0 0 15px rgba(124, 58, 237, 0.1)'
            }}
        >
            <h2
                className="text-2xl font-bold mb-8 text-center"
                style={{
                    textShadow: '0 0 10px rgba(216, 180, 254, 0.8), 0 0 20px rgba(167, 139, 250, 0.6), 0 0 30px rgba(124, 58, 237, 0.4)'
                }}
            >
                NEURAL BATTLEFIELD
            </h2>

            <div className="relative h-96 flex items-center justify-center">
                {/* Connection Lines */}
                <svg className="absolute inset-0 w-full h-full" style={{ zIndex: 0 }}>
                    <defs>
                        <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="#ef4444" stopOpacity="0.5" />
                            <stop offset="100%" stopColor="#7c3aed" stopOpacity="0.5" />
                        </linearGradient>
                        <linearGradient id="lineGradient2" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="#7c3aed" stopOpacity="0.5" />
                            <stop offset="100%" stopColor="#10b981" stopOpacity="0.5" />
                        </linearGradient>
                    </defs>

                    {/* Red Agent to Target */}
                    <line
                        x1="20%"
                        y1="50%"
                        x2="50%"
                        y2="50%"
                        stroke="url(#lineGradient)"
                        strokeWidth="3"
                        strokeDasharray="5,5"
                    />

                    {/* Target to Blue Agent */}
                    <line
                        x1="50%"
                        y1="50%"
                        x2="80%"
                        y2="50%"
                        stroke="url(#lineGradient2)"
                        strokeWidth="3"
                        strokeDasharray="5,5"
                    />

                    {/* Laser Beam - Red to Target */}
                    <AnimatePresence>
                        {simulationState === 'ATTACK' && (
                            <motion.circle
                                cx="20%"
                                cy="50%"
                                r="4"
                                fill="#ef4444"
                                initial={{ cx: '20%' }}
                                animate={{ cx: '50%' }}
                                exit={{ opacity: 0 }}
                                transition={{ duration: 1.5, ease: 'linear' }}
                                style={{
                                    filter: 'drop-shadow(0 0 8px #ef4444)',
                                }}
                            />
                        )}
                    </AnimatePresence>

                    {/* Laser Beam - Target to Blue */}
                    <AnimatePresence>
                        {simulationState === 'DEFENSE' && (
                            <motion.circle
                                cx="50%"
                                cy="50%"
                                r="4"
                                fill="#10b981"
                                initial={{ cx: '50%' }}
                                animate={{ cx: '80%' }}
                                exit={{ opacity: 0 }}
                                transition={{ duration: 1.5, ease: 'linear' }}
                                style={{
                                    filter: 'drop-shadow(0 0 8px #10b981)',
                                }}
                            />
                        )}
                    </AnimatePresence>
                </svg>

                {/* Red Agent (Attacker) */}
                <motion.div
                    className="absolute left-[10%] top-1/2 -translate-y-1/2"
                    animate={{ y: [-5, 5, -5] }}
                    transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                    style={{ zIndex: 10 }}
                >
                    <div className="relative">
                        {/* Breathing Ring Animation */}
                        <AnimatePresence>
                            {simulationState === 'ATTACK' && (
                                <motion.div
                                    className="absolute inset-0 rounded-full border-2 border-danger"
                                    initial={{ scale: 1, opacity: 0.8 }}
                                    animate={{
                                        scale: [1, 1.3, 1],
                                        opacity: [0.8, 0.3, 0.8]
                                    }}
                                    exit={{ opacity: 0 }}
                                    transition={{
                                        duration: 1.5,
                                        repeat: Infinity,
                                        ease: "easeInOut"
                                    }}
                                    style={{
                                        boxShadow: '0 0 20px rgba(239, 68, 68, 0.8)'
                                    }}
                                />
                            )}
                        </AnimatePresence>

                        <div
                            className="p-6 bg-danger/20 rounded-full border-2 border-danger relative z-10"
                            style={{
                                boxShadow: '0 0 15px rgba(239, 68, 68, 0.5), inset 0 0 15px rgba(239, 68, 68, 0.1)'
                            }}
                        >
                            <Skull className="w-12 h-12 text-danger" />
                        </div>

                        {/* Status Badge */}
                        <div className="absolute -bottom-12 left-1/2 -translate-x-1/2 whitespace-nowrap">
                            <span className="text-xs text-danger font-bold block mb-1">RED AGENT</span>
                            <motion.span
                                className={`text-xs font-mono ${redBadge.color} px-2 py-1 rounded border ${redBadge.color.replace('text-', 'border-')}`}
                                animate={redBadge.blink ? { opacity: [1, 0.3, 1] } : {}}
                                transition={redBadge.blink ? { duration: 0.8, repeat: Infinity } : {}}
                                style={{
                                    backgroundColor: 'rgba(0, 0, 0, 0.5)'
                                }}
                            >
                                {redBadge.text}
                            </motion.span>
                        </div>
                    </div>
                </motion.div>

                {/* Target System (Center) */}
                <motion.div
                    className="relative"
                    animate={{ scale: [1, 1.05, 1] }}
                    transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                    style={{ zIndex: 10 }}
                >
                    <div className="relative">
                        <motion.div
                            className="p-8 bg-primary/20 rounded-full border-4 border-primary"
                            animate={{
                                borderColor: simulationState === 'SECURED' ? '#10b981' :
                                    simulationState === 'ATTACK' ? '#ef4444' :
                                        simulationState === 'DEFENSE' ? '#eab308' : '#7c3aed'
                            }}
                            transition={{ duration: 0.5 }}
                            style={{
                                boxShadow: '0 0 15px rgba(124, 58, 237, 0.5), inset 0 0 15px rgba(124, 58, 237, 0.1)'
                            }}
                        >
                            <Target className="w-16 h-16 text-primary" />
                        </motion.div>

                        {/* Status Badge */}
                        <div className="absolute -bottom-12 left-1/2 -translate-x-1/2 whitespace-nowrap">
                            <span className="text-xs text-primary font-bold block mb-1">TARGET SYSTEM</span>
                            <motion.span
                                className={`text-xs font-mono ${targetBadge.color} px-2 py-1 rounded border ${targetBadge.color.replace('text-', 'border-')}`}
                                style={{
                                    backgroundColor: 'rgba(0, 0, 0, 0.5)'
                                }}
                            >
                                {targetBadge.text}
                            </motion.span>
                        </div>
                    </div>
                </motion.div>

                {/* Blue Agent (Defender) */}
                <motion.div
                    className="absolute right-[10%] top-1/2 -translate-y-1/2"
                    animate={{ y: [5, -5, 5] }}
                    transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
                    style={{ zIndex: 10 }}
                >
                    <div className="relative">
                        <div
                            className="p-6 bg-success/20 rounded-full border-2 border-success"
                            style={{
                                boxShadow: '0 0 15px rgba(16, 185, 129, 0.5), inset 0 0 15px rgba(16, 185, 129, 0.1)'
                            }}
                        >
                            <Shield className="w-12 h-12 text-success" />
                        </div>

                        {/* Status Badge */}
                        <div className="absolute -bottom-12 left-1/2 -translate-x-1/2 whitespace-nowrap">
                            <span className="text-xs text-success font-bold block mb-1">BLUE AGENT</span>
                            <motion.span
                                className={`text-xs font-mono ${blueBadge.color} px-2 py-1 rounded border ${blueBadge.color.replace('text-', 'border-')}`}
                                animate={blueBadge.blink ? { opacity: [1, 0.3, 1] } : {}}
                                transition={blueBadge.blink ? { duration: 0.8, repeat: Infinity } : {}}
                                style={{
                                    backgroundColor: 'rgba(0, 0, 0, 0.5)'
                                }}
                            >
                                {blueBadge.text}
                            </motion.span>
                        </div>
                    </div>
                </motion.div>
            </div>

            {/* Simulate Attack Button */}
            <div className="mt-16 text-center">
                <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={async () => {
                        // Send POST request to start simulation
                        try {
                            const response = await fetch('http://localhost:8000/start_simulation', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ target_url: 'http://localhost:3000', mode: 'quick' })
                            });
                            if (response.ok) {
                                const data = await response.json();
                                console.log('Simulation started:', data);
                                onSimulateAttack(); // Call the prop callback to update UI state
                            }
                        } catch (error) {
                            console.error('Failed to start simulation:', error);
                        }
                    }}
                    disabled={simulationState !== 'IDLE'}
                    className={`px-8 py-3 border-2 font-bold rounded-lg transition-colors ${simulationState !== 'IDLE'
                        ? 'bg-gray-700/20 border-gray-600 text-gray-500 cursor-not-allowed'
                        : 'bg-danger/20 border-danger text-danger hover:bg-danger/30'
                        }`}
                    style={{
                        boxShadow: simulationState === 'IDLE'
                            ? '0 0 15px rgba(239, 68, 68, 0.5), inset 0 0 15px rgba(239, 68, 68, 0.1)'
                            : 'none'
                    }}
                >
                    {simulationState === 'IDLE' ? 'SIMULATE ATTACK' : 'SIMULATION RUNNING...'}
                </motion.button>
            </div>
        </div>
    );
}
