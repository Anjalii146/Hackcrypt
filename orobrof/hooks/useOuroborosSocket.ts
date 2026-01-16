'use client';

import { useState, useEffect } from 'react';

export interface OuroborosEvent {
    type: 'ATTACK' | 'DEFENSE' | 'GAS_UPDATE' | 'MINT_PROOF';
    payload: string;
    timestamp: number;
    gasConsumed?: number;
}

const ATTACK_TYPES = [
    'SQL Injection',
    'XSS Attack',
    'CSRF Exploit',
    'Buffer Overflow',
    'Zero-Day Exploit',
    'DDoS Attack',
];

const DEFENSE_TYPES = [
    'Patch Applied',
    'Firewall Updated',
    'Intrusion Blocked',
    'Vulnerability Fixed',
    'Security Hardened',
];

export function useOuroborosSocket() {
    const [events, setEvents] = useState<OuroborosEvent[]>([]);
    const [isConnected, setIsConnected] = useState(true);

    useEffect(() => {
        // Simulate initial connection
        const initialEvent: OuroborosEvent = {
            type: 'GAS_UPDATE',
            payload: 'System Online - War Room Initialized',
            timestamp: Date.now(),
        };
        setEvents([initialEvent]);

        // Simulate periodic events
        const interval = setInterval(() => {
            const eventType = Math.random() > 0.5 ? 'ATTACK' : 'DEFENSE';

            let newEvent: OuroborosEvent;

            if (eventType === 'ATTACK') {
                const attackType = ATTACK_TYPES[Math.floor(Math.random() * ATTACK_TYPES.length)];
                newEvent = {
                    type: 'ATTACK',
                    payload: attackType,
                    timestamp: Date.now(),
                    gasConsumed: Math.floor(Math.random() * 50) + 10,
                };
            } else {
                const defenseType = DEFENSE_TYPES[Math.floor(Math.random() * DEFENSE_TYPES.length)];
                newEvent = {
                    type: 'DEFENSE',
                    payload: defenseType,
                    timestamp: Date.now(),
                };
            }

            setEvents(prev => [...prev, newEvent]);

            // Occasionally mint proof
            if (Math.random() > 0.8) {
                setTimeout(() => {
                    const proofEvent: OuroborosEvent = {
                        type: 'MINT_PROOF',
                        payload: `Proof NFT #${Math.floor(Math.random() * 1000)}`,
                        timestamp: Date.now(),
                    };
                    setEvents(prev => [...prev, proofEvent]);
                }, 1000);
            }
        }, 5000); // Event every 5 seconds

        return () => clearInterval(interval);
    }, []);

    const simulateAttack = () => {
        const attackType = ATTACK_TYPES[Math.floor(Math.random() * ATTACK_TYPES.length)];
        const attackEvent: OuroborosEvent = {
            type: 'ATTACK',
            payload: attackType,
            timestamp: Date.now(),
            gasConsumed: Math.floor(Math.random() * 50) + 10,
        };
        setEvents(prev => [...prev, attackEvent]);

        // Trigger defense after attack
        setTimeout(() => {
            const defenseType = DEFENSE_TYPES[Math.floor(Math.random() * DEFENSE_TYPES.length)];
            const defenseEvent: OuroborosEvent = {
                type: 'DEFENSE',
                payload: defenseType,
                timestamp: Date.now(),
            };
            setEvents(prev => [...prev, defenseEvent]);
        }, 1500);
    };

    return {
        events,
        isConnected,
        simulateAttack,
    };
}
