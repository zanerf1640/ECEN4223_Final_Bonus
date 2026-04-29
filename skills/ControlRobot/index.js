const WebSocket = require('ws');

module.exports = async function run(params) {
    return new Promise((resolve) => {
        const { linear_x, angular_z, duration } = params;
        const moveTime = (Number(duration) || 1.0) * 1000;
        
        // IMPORTANT: Use localhost if Gazebo is on this same machine
        const ws = new WebSocket('ws://127.0.0.1:9090'); 
        
        console.log(`[OpenClaw] Connecting to bridge at ws://127.0.0.1:9090...`);

        ws.on('open', () => {
            console.log("✅ WebSocket Connected. Advertising topic...");
            
            // 1. Advertise the topic 
            ws.send(JSON.stringify({
                op: 'advertise',
                topic: '/openclaw/cmd_vel',
                type: 'geometry_msgs/msg/Twist'
            }));
            
            // 2. WAIT: Give the ROS 2 Discovery system time to see the new advertiser
            setTimeout(() => {
                console.log(`🚀 Sending Movement: x=${linear_x}, z=${angular_z}`);
                ws.send(JSON.stringify({
                    op: 'publish',
                    topic: '/openclaw/cmd_vel',
                    msg: {
                        linear: { x: Number(linear_x) || 0.0, y: 0.0, z: 0.0 },
                        angular: { x: 0.0, y: 0.0, z: Number(angular_z) || 0.0 }
                    }
                }));
                
                // 3. Keep the connection alive for the duration of the movement [cite: 163]
                setTimeout(() => {
                    console.log("🛑 Sending Stop Command...");
                    ws.send(JSON.stringify({
                        op: 'publish',
                        topic: '/openclaw/cmd_vel',
                        msg: { linear: { x: 0.0, y: 0.0, z: 0.0 }, angular: { x: 0.0, y: 0.0, z: 0.0 } }
                    }));

                    // 4. Final short delay to ensure the stop message clears the buffer
                    setTimeout(() => {
                        ws.close();
                        resolve(`Movement finished after ${duration}s`);
                    }, 200);
                }, moveTime);
            }, 1000); // 1-second "settling" delay is crucial for rosbridge
        });

        ws.on('error', (err) => {
            console.error(`❌ Connection Error: ${err.message}`);
            resolve(`Error connecting to bridge: ${err.message}`);
        });
    });
};