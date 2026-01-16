'use client';

import { ConnectButton } from '@rainbow-me/rainbowkit';
import { motion, AnimatePresence, useSpring, useTransform } from 'framer-motion';
import { Fuel } from 'lucide-react';
import { useEffect, useState } from 'react';

interface GasStationProps {
    gasBalance: number;
    onGasChange?: (newBalance: number) => void;
}

export function GasStation({ gasBalance, onGasChange }: GasStationProps) {
    const [isFlashing, setIsFlashing] = useState(false);
    const [prevBalance, setPrevBalance] = useState(gasBalance);

    // Smooth countdown animation
    const spring = useSpring(gasBalance, {
        stiffness: 100,
        damping: 30,
        mass: 1
    });

    useEffect(() => {
        spring.set(gasBalance);
    }, [gasBalance, spring]);

    useEffect(() => {
        if (gasBalance < prevBalance) {
            // Flash red for 500ms when balance decreases
            setIsFlashing(true);
            const timer = setTimeout(() => setIsFlashing(false), 500);
            setPrevBalance(gasBalance);
            return () => clearTimeout(timer);
        }
        setPrevBalance(gasBalance);
    }, [gasBalance, prevBalance]);

    return (
        <div
            className="bg-panel/80 backdrop-blur-xl border border-primary/20 rounded-lg p-6"
            style={{
                boxShadow: '0 0 15px rgba(124, 58, 237, 0.5), inset 0 0 15px rgba(124, 58, 237, 0.1)'
            }}
        >
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <motion.div
                        animate={{
                            rotate: isFlashing ? [0, -10, 10, -10, 0] : 0,
                            scale: isFlashing ? [1, 1.1, 1] : 1
                        }}
                        transition={{ duration: 0.5 }}
                        className="p-3 bg-primary/20 rounded-lg"
                    >
                        <Fuel className="w-8 h-8 text-primary" />
                    </motion.div>

                    <div>
                        <h2 className="text-sm text-glow/60 uppercase tracking-wider">
                            WEIL Token Balance
                        </h2>
                        <motion.div
                            animate={{
                                color: isFlashing ? '#ef4444' : '#d8b4fe',
                                scale: isFlashing ? [1, 1.15, 1] : 1
                            }}
                            transition={{ duration: 0.5 }}
                            className="text-4xl font-bold"
                            style={{
                                textShadow: isFlashing
                                    ? '0 0 10px rgba(239, 68, 68, 0.8), 0 0 20px rgba(239, 68, 68, 0.6)'
                                    : '0 0 10px rgba(216, 180, 254, 0.8), 0 0 20px rgba(167, 139, 250, 0.6), 0 0 30px rgba(124, 58, 237, 0.4)'
                            }}
                        >
                            <motion.span>
                                {Math.round(spring.get()).toLocaleString()}
                            </motion.span>
                        </motion.div>
                    </div>
                </div>

                <div className="flex items-center gap-4">
                    <div className="flex items-center gap-2">
                        <div className="w-2 h-2 bg-success rounded-full animate-pulse" />
                        <span className="text-sm text-success">ONLINE</span>
                    </div>
                    <ConnectButton />
                </div>
            </div>
        </div>
    );
}
