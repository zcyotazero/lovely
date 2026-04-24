import streamlit as st
import streamlit.components.v1 as components

# 设置页面配置
st.set_page_config(page_title="霓虹小狗奇妙冒险", layout="centered")

st.title("🐶 霓虹小狗奇妙冒险")
st.write("将鼠标悬停在粒子阵列上触发形态变化，点击进入赛博空间！(键盘左右键 / A和D键 / 点击屏幕左右侧移动)")

# 核心游戏逻辑 (纯代码绘制高级图形，无需任何外部图片)
html_code = """
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {
            margin: 0;
            padding: 0;
            background-color: #121212;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            overflow: hidden;
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
        }
        canvas {
            background-color: #050510;
            box-shadow: 0 0 40px rgba(0, 255, 255, 0.2), 0 0 20px rgba(255, 0, 100, 0.2);
            border-radius: 12px;
            cursor: pointer;
        }
    </style>
</head>
<body>
    <canvas id="gameCanvas" width="400" height="600"></canvas>
    
    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');

        // 游戏状态: 0=粒子主页, 1=游戏中, 2=游戏结束
        let gameState = 0; 
        let score = 0;
        let globalTime = 0;

        // --- 阶段1：高级引力连线(Plexus)粒子系统 ---
        const numParticles = 200; // 数量适中以保证连线特效流畅
        let particles = [];
        let isHovering = false;
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;

        function getHeartPoint(t) {
            const scale = 14;
            const x = 16 * Math.pow(Math.sin(t), 3);
            const y = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
            return { x: centerX + x * scale, y: centerY + y * scale };
        }

        function getMousePoint(i, total) {
            const ratio = i / total;
            let x, y;
            const scale = 1.3;
            if (ratio < 0.6) { 
                const angle = ratio / 0.6 * Math.PI * 2;
                x = centerX + Math.cos(angle) * 50 * scale;
                y = centerY + Math.sin(angle) * 35 * scale + 25;
            } else if (ratio < 0.8) { 
                const angle = (ratio - 0.6) / 0.2 * Math.PI * 2;
                x = centerX - 40 * scale + Math.cos(angle) * 22 * scale;
                y = centerY - 35 * scale + Math.sin(angle) * 22 * scale;
            } else { 
                const angle = (ratio - 0.8) / 0.2 * Math.PI * 2;
                x = centerX + 40 * scale + Math.cos(angle) * 22 * scale;
                y = centerY - 35 * scale + Math.sin(angle) * 22 * scale;
            }
            return { x, y };
        }

        for (let i = 0; i < numParticles; i++) {
            const t = i / numParticles * Math.PI * 2;
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                vx: 0, vy: 0,
                heartTarget: getHeartPoint(t),
                mouseTarget: getMousePoint(i, numParticles),
                baseColor: isHovering ? [150, 150, 150] : [255, 50, 100],
                size: Math.random() * 2 + 1.5
            });
        }

        // --- 阶段2：跑酷小游戏配置 ---
        let player = { x: 200, y: 500, size: 40, speed: 6 };
        let obstacles = [];
        let gameSpeed = 5;
        let keys = { ArrowLeft: false, ArrowRight: false };

        // --- 交互监听 ---
        canvas.addEventListener('mousemove', (e) => {
            const rect = canvas.getBoundingClientRect();
            const mouseX = e.clientX - rect.left;
            const mouseY = e.clientY - rect.top;
            if (gameState === 0) {
                const dist = Math.hypot(mouseX - centerX, mouseY - centerY);
                isHovering = dist < 130;
            }
        });

        canvas.addEventListener('mousedown', () => {
            if (gameState === 0 && isHovering) { resetGame(); gameState = 1; }
            else if (gameState === 2) { resetGame(); gameState = 1; }
        });

        canvas.addEventListener('touchstart', (e) => {
            const rect = canvas.getBoundingClientRect();
            const touchX = e.touches[0].clientX - rect.left;
            if (gameState === 0) { gameState = 1; resetGame(); }
            else if (gameState === 1) {
                if (touchX < canvas.width / 2) keys.ArrowLeft = true;
                else keys.ArrowRight = true;
            } else if (gameState === 2) { gameState = 1; resetGame(); }
            e.preventDefault();
        }, {passive: false});

        canvas.addEventListener('touchend', () => { keys.ArrowLeft = false; keys.ArrowRight = false; });
        window.addEventListener('keydown', (e) => {
            if (e.code === 'ArrowLeft' || e.code === 'KeyA') keys.ArrowLeft = true;
            if (e.code === 'ArrowRight' || e.code === 'KeyD') keys.ArrowRight = true;
        });
        window.addEventListener('keyup', (e) => {
            if (e.code === 'ArrowLeft' || e.code === 'KeyA') keys.ArrowLeft = false;
            if (e.code === 'ArrowRight' || e.code === 'KeyD') keys.ArrowRight = false;
        });

        function resetGame() {
            player.x = canvas.width / 2;
            obstacles = [];
            score = 0;
            gameSpeed = 6;
            keys.ArrowLeft = false; keys.ArrowRight = false;
        }

        // ==========================================
        // 精致代码绘图函数
        // ==========================================

        // 绘制带透视的合成器迷幻背景
        function drawSynthwaveBackground(ctx, w, h, time) {
            // 渐变星空
            let sky = ctx.createLinearGradient(0, 0, 0, h*0.55);
            sky.addColorStop(0, '#090514');
            sky.addColorStop(1, '#2c0c3b');
            ctx.fillStyle = sky;
            ctx.fillRect(0, 0, w, h*0.55);

            // 星星闪烁
            ctx.fillStyle = '#fff';
            for(let i=0; i<30; i++) {
                let sx = (Math.sin(i * 943) * 0.5 + 0.5) * w;
                let sy = (Math.cos(i * 123) * 0.5 + 0.5) * h * 0.5;
                let sSize = Math.sin(time*0.05 + i) * 1.5 + 1.5;
                if(sSize > 0) {
                    ctx.beginPath(); ctx.arc(sx, sy, sSize, 0, Math.PI*2); ctx.fill();
                }
            }

            // 赛博落日
            ctx.shadowBlur = 40; ctx.shadowColor = '#ff2a5f';
            let sunGrad = ctx.createLinearGradient(0, h*0.2, 0, h*0.55);
            sunGrad.addColorStop(0, '#ffd700'); sunGrad.addColorStop(1, '#ff2a5f');
            ctx.fillStyle = sunGrad;
            ctx.beginPath(); ctx.arc(w/2, h*0.55, 80, Math.PI, 0); ctx.fill();
            ctx.shadowBlur = 0; // 重置阴影

            // 渐变地面
            let ground = ctx.createLinearGradient(0, h*0.55, 0, h);
            ground.addColorStop(0, '#0a001a'); ground.addColorStop(1, '#000000');
            ctx.fillStyle = ground;
            ctx.fillRect(0, h*0.55, w, h*0.45);

            // 3D透视流光网格
            ctx.strokeStyle = 'rgba(0, 255, 255, 0.6)';
            ctx.lineWidth = 1.5;
            let moveY = (time * gameSpeed) % 40;
            
            // 横线 (透视拉伸)
            for (let i = 0; i < 15; i++) {
                let yOffset = Math.pow(i / 15, 2.5) * (h * 0.45);
                let currentY = h*0.55 + ((yOffset + moveY * Math.pow(i/15, 2)) % (h * 0.45));
                ctx.beginPath(); ctx.moveTo(0, currentY); ctx.lineTo(w, currentY); ctx.stroke();
            }
            // 竖线 (透视散开)
            for (let i = -10; i <= 10; i++) {
                let topX = w/2 + i * 15;
                let bottomX = w/2 + i * 120;
                ctx.beginPath(); ctx.moveTo(topX, h*0.55); ctx.lineTo(bottomX, h); ctx.stroke();
            }
        }

        // 绘制奔跑的机械小狗
        function drawDog(ctx, x, y, time) {
            ctx.save();
            ctx.translate(x, y);
            
            // 奔跑的上下颠簸感
            let bounce = Math.abs(Math.sin(time * 0.3)) * 5;
            ctx.translate(0, -bounce);

            // 发光轮廓
            ctx.shadowBlur = 10; ctx.shadowColor = '#ffa500';

            // 身体
            ctx.fillStyle = '#f39c12';
            ctx.beginPath(); ctx.roundRect(-20, -15, 45, 22, 8); ctx.fill();
            
            // 头部
            ctx.fillStyle = '#e67e22';
            ctx.beginPath(); ctx.arc(22, -22, 14, 0, Math.PI*2); ctx.fill();
            
            // 耳朵 (随跑动拍打)
            let earFlap = Math.sin(time * 0.3) * 0.2;
            ctx.fillStyle = '#d35400';
            ctx.save();
            ctx.translate(18, -30); ctx.rotate(-Math.PI/6 + earFlap);
            ctx.beginPath(); ctx.ellipse(0, 0, 5, 12, 0, 0, Math.PI*2); ctx.fill();
            ctx.restore();

            // 赛博眼镜/眼睛
            ctx.fillStyle = '#00ffff';
            ctx.shadowColor = '#00ffff'; ctx.shadowBlur = 15;
            ctx.fillRect(25, -28, 8, 4);
            ctx.shadowBlur = 0;

            // 腿部动画 (交替摆动)
            let swing = Math.sin(time * 0.3) * 12;
            ctx.strokeStyle = '#d35400'; ctx.lineWidth = 6; ctx.lineCap = 'round';
            
            // 后左腿
            ctx.beginPath(); ctx.moveTo(-10, 5); ctx.lineTo(-10 - swing, 18); ctx.stroke();
            // 前左腿
            ctx.beginPath(); ctx.moveTo(15, 5); ctx.lineTo(15 + swing, 18); ctx.stroke();
            
            // 身体再画一层遮住背面的腿
            ctx.fillStyle = '#f39c12';
            ctx.beginPath(); ctx.roundRect(-20, -15, 45, 22, 8); ctx.fill();

            // 后右腿
            ctx.beginPath(); ctx.moveTo(-5, 5); ctx.lineTo(-5 + swing, 18); ctx.stroke();
            // 前右腿
            ctx.beginPath(); ctx.moveTo(20, 5); ctx.lineTo(20 - swing, 18); ctx.stroke();

            // 尾巴 (晃动)
            let tailWag = Math.sin(time * 0.4) * 10;
            ctx.beginPath(); ctx.moveTo(-20, -10); ctx.quadraticCurveTo(-35, -20, -30 + tailWag, -25); ctx.stroke();

            ctx.restore();
        }

        // 绘制霓虹水晶障碍物
        function drawObstacle(ctx, x, y, size) {
            ctx.save();
            ctx.translate(x, y);
            ctx.shadowColor = '#00ffcc';
            ctx.shadowBlur = 20;

            // 水晶主体
            ctx.fillStyle = 'rgba(0, 255, 204, 0.8)';
            ctx.beginPath();
            ctx.moveTo(0, -size);    // 顶
            ctx.lineTo(size/2, 0);   // 右
            ctx.lineTo(0, size);     // 底
            ctx.lineTo(-size/2, 0);  // 左
            ctx.closePath();
            ctx.fill();

            // 水晶高光
            ctx.fillStyle = 'rgba(255, 255, 255, 0.6)';
            ctx.beginPath();
            ctx.moveTo(0, -size);
            ctx.lineTo(size/4, 0);
            ctx.lineTo(0, size/2);
            ctx.lineTo(-size/4, 0);
            ctx.closePath();
            ctx.fill();

            ctx.restore();
        }

        // ==========================================
        // 主循环
        // ==========================================
        function loop() {
            globalTime++;
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            if (gameState === 0) {
                // 高级 Plexus 连线粒子系统
                const beatScale = isHovering ? 1 : 1 + 0.1 * Math.sin(globalTime * 0.1);
                const targetColor = isHovering ? [150, 150, 150] : [255, 50, 100];

                ctx.fillStyle = '#050510';
                ctx.fillRect(0,0,canvas.width,canvas.height);

                // 更新与绘制粒子
                particles.forEach((p, index) => {
                    let targetX = isHovering ? p.mouseTarget.x : centerX + (p.heartTarget.x - centerX) * beatScale;
                    let targetY = isHovering ? p.mouseTarget.y : centerY + (p.heartTarget.y - centerY) * beatScale;

                    // 弹簧物理缓动
                    p.vx += (targetX - p.x) * 0.02;
                    p.vy += (targetY - p.y) * 0.02;
                    p.vx *= 0.82; // 摩擦力
                    p.vy *= 0.82;
                    p.x += p.vx;
                    p.y += p.vy;

                    // 颜色渐变
                    p.baseColor[0] += (targetColor[0] - p.baseColor[0]) * 0.1;
                    p.baseColor[1] += (targetColor[1] - p.baseColor[1]) * 0.1;
                    p.baseColor[2] += (targetColor[2] - p.baseColor[2]) * 0.1;
                    let colorStr = `rgb(${p.baseColor[0]},${p.baseColor[1]},${p.baseColor[2]})`;

                    ctx.fillStyle = colorStr;
                    ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2); ctx.fill();

                    // Plexus 连线特效 (计算周围粒子距离)
                    for(let j = index + 1; j < numParticles; j++) {
                        let p2 = particles[j];
                        let dx = p.x - p2.x;
                        let dy = p.y - p2.y;
                        let distSq = dx*dx + dy*dy;
                        if(distSq < 1500) { // 距离近则连线
                            ctx.strokeStyle = `rgba(${p.baseColor[0]},${p.baseColor[1]},${p.baseColor[2]}, ${1 - Math.sqrt(distSq)/38})`;
                            ctx.lineWidth = 0.5;
                            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
                        }
                    }
                });
                
                ctx.fillStyle = 'rgba(255,255,255,0.8)';
                ctx.font = '500 18px "Microsoft YaHei"';
                ctx.textAlign = 'center';
                ctx.fillText(isHovering ? '[ 信号捕获: 点击小老鼠跃迁 ]' : '等待信号: 将鼠标移至阵列中心', centerX, canvas.height - 40);

            } else if (gameState === 1) {
                // 绘制赛博背景
                drawSynthwaveBackground(ctx, canvas.width, canvas.height, globalTime);

                // 更新玩家
                if (keys.ArrowLeft) player.x -= player.speed;
                if (keys.ArrowRight) player.x += player.speed;
                if (player.x < 30) player.x = 30;
                if (player.x > canvas.width - 30) player.x = canvas.width - 30;

                // 生成与更新障碍物
                if (globalTime % Math.max(20, 60 - Math.floor(score/150)) === 0) {
                    obstacles.push({
                        x: Math.random() * (canvas.width - 60) + 30,
                        y: canvas.height * 0.55, // 从地平线出现
                        size: 5,
                        baseX: Math.random() * (canvas.width - 60) + 30 // 透视扩散终点
                    });
                }

                for (let i = obstacles.length - 1; i >= 0; i--) {
                    let obs = obstacles[i];
                    // 透视加速掉落
                    obs.y += gameSpeed * (obs.size / 10);
                    obs.size += 0.2; // 近大远小
                    
                    // 向外扩散的透视感
                    if(obs.x < canvas.width/2) obs.x -= 0.5;
                    else obs.x += 0.5;

                    drawObstacle(ctx, obs.x, obs.y, obs.size);

                    // 碰撞检测 (真实命中判定)
                    const dist = Math.hypot(player.x - obs.x, player.y - obs.y);
                    if (dist < (20 + obs.size * 0.7)) {
                        gameState = 2; // Game Over
                    }

                    if (obs.y > canvas.height + 50) obstacles.splice(i, 1);
                }

                score += 1;
                if (score % 500 === 0) gameSpeed += 0.5;

                // 绘制动画小狗
                drawDog(ctx, player.x, player.y, globalTime);

                // 赛博 UI
                ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
                ctx.fillRect(10, 15, 180, 40);
                ctx.fillStyle = '#00ffff';
                ctx.font = 'bold 20px "Courier New"';
                ctx.textAlign = 'left';
                ctx.fillText(`DIST: ${score} m`, 25, 42);

            } else if (gameState === 2) {
                // 游戏结束保留最后一帧背景
                ctx.fillStyle = 'rgba(10, 0, 20, 0.85)';
                ctx.fillRect(0, 0, canvas.width, canvas.height);

                ctx.shadowBlur = 15;
                ctx.shadowColor = '#ff2a5f';
                ctx.fillStyle = '#ff2a5f';
                ctx.font = 'bold 36px "Microsoft YaHei"';
                ctx.textAlign = 'center';
                ctx.fillText("小狗想吃青稞烤馍", centerX, centerY - 60);

                ctx.shadowBlur = 0;
                ctx.fillStyle = '#00ffff';
                ctx.font = 'bold 24px "Courier New"';
                ctx.fillText(`TOTAL DISTANCE: ${score} m`, centerX, centerY + 10);

                ctx.fillStyle = '#fff';
                ctx.font = '20px "Microsoft YaHei"';
                // 呼吸闪烁效果
                ctx.globalAlpha = Math.abs(Math.sin(globalTime * 0.05)) * 0.5 + 0.5;
                ctx.fillText("[ 点击屏幕重新连接 ]", centerX, centerY + 100);
                ctx.globalAlpha = 1.0;
            }

            requestAnimationFrame(loop);
        }

        loop(); 
    </script>
</body>
</html>
"""

# 渲染
components.html(html_code, height=620)

st.markdown("""
### 💡 技术与体验升级说明：
这一次没有使用任何简陋的 Emoji 或外部图片，而是采用了硬核的 **Canvas 原生渲染技术**：
1. **Plexus 粒子技术**：主页的爱心和老鼠使用了带“弹簧物理缓动”和“节点连线”的高级算法，这会让它们看起来非常有科技感和生命力。
2. **纯代码逐帧动画**：游戏中的小狗完全是由代码实时计算画出来的！你会看到它的四条腿在真实交替奔跑，耳朵和尾巴也在随着运动惯性摇摆。
3. **3D 透视赛博朋克空间**：游戏背景不是静态图片，而是通过数学透视公式算出来的流光网格地面，障碍物掉落时也有“近大远小”的真实 3D 视觉拉伸感。
""")
