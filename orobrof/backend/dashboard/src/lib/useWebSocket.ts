import { useEffect, useState, useRef } from 'react';

export function useWebSocket(url: string) {
    const [socket, setSocket] = useState<WebSocket | null>(null);
    const [isConnected, setIsConnected] = useState(false);
    const [lastMessage, setLastMessage] = useState<any>(null);
    const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
    const reconnectAttempt = useRef(0);

    const connect = () => {
        try {
            console.log(`🔌 Attempting WebSocket connection to ${url}...`);
            const ws = new WebSocket(url);

            ws.onopen = () => {
                console.log('✅ WebSocket connected successfully');
                setIsConnected(true);
                reconnectAttempt.current = 0; // Reset reconnect counter
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    console.log('📨 Received message:', data.type);
                    setLastMessage(data);
                } catch (e) {
                    console.error('❌ Error parsing message:', e);
                }
            };

            ws.onclose = (event) => {
                console.log(`🔌 WebSocket disconnected (code: ${event.code}, reason: ${event.reason})`);
                setIsConnected(false);

                // Attempt to reconnect with exponential backoff
                const delay = Math.min(1000 * Math.pow(2, reconnectAttempt.current), 10000);
                reconnectAttempt.current++;

                console.log(`🔄 Will reconnect in ${delay}ms (attempt #${reconnectAttempt.current})`);
                reconnectTimeoutRef.current = setTimeout(() => {
                    connect();
                }, delay);
            };

            ws.onerror = (error) => {
                console.error('❌ WebSocket error:', error);
            };

            setSocket(ws);
        } catch (error) {
            console.error('❌ Failed to create WebSocket:', error);
        }
    };

    useEffect(() => {
        connect();

        return () => {
            if (reconnectTimeoutRef.current) {
                clearTimeout(reconnectTimeoutRef.current);
            }
            if (socket) {
                socket.close();
            }
        };
    }, [url]);

    return { socket, isConnected, lastMessage };
}
