import streamlit as st
import streamlit.components.v1 as components

# 设置页面配置
st.set_page_config(page_title="小狗跑酷与粒子爱心", layout="centered")

st.title("🐶 小狗奇妙冒险")
st.write("将鼠标悬停在爱心上看看会发生什么，然后点击它！(支持键盘左右键或点击屏幕左右侧移动小狗)")

# 核心的游戏与动画逻辑 (HTML + Canvas + JS)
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
            background-color: #1e1e1e;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            overflow: hidden;
            font-family: 'Microsoft YaHei', sans-serif;
        }
        canvas {
            background-color: #2b2b2b;
            box-shadow: 0 0 20px rgba(0, 0, 0, 0.5);
            border-radius: 10px;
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

        // --- 阶段1：粒子系统 (爱心与老鼠) ---
        const numParticles = 400;
        let particles = [];
        let mouseX = 0;
        let mouseY = 0;
        let isHovering = false;
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2;

        // 生成爱心形状的坐标
        function getHeartPoint(t) {
            const scale = 12;
            const x = 16 * Math.pow(Math.sin(t), 3);
            const y = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
            return { x: centerX + x * scale, y: centerY + y * scale };
        }

        // 生成老鼠形状的坐标 (简单的几何拼凑：大圆身体+两个小圆耳朵)
        function getMousePoint(i, total) {
            const ratio = i / total;
            let x, y;
            const scale = 1.2;
            if (ratio < 0.6) { // 身体
                const angle = ratio / 0.6 * Math.PI * 2;
                x = centerX + Math.cos(angle) * 50 * scale;
                y = centerY + Math.sin(angle) * 50 * scale + 20;
            } else if (ratio < 0.8) { // 左耳
                const angle = (ratio - 0.6) / 0.2 * Math.PI * 2;
                x = centerX - 40 * scale + Math.cos(angle) * 25 * scale;
                y = centerY - 30 * scale + Math.sin(angle) * 25 * scale;
            } else { // 右耳
                const angle = (ratio - 0.8) / 0.2 * Math.PI * 2;
                x = centerX + 40 * scale + Math.cos(angle) * 25 * scale;
                y = centerY - 30 * scale + Math.sin(angle) * 25 * scale;
            }
            return { x, y };
        }

        // 初始化粒子
        for (let i = 0; i < numParticles; i++) {
            const t = i / numParticles * Math.PI * 2;
            particles.push({
                x: Math.random() * canvas.width,
                y: Math.random() * canvas.height,
                heartTarget: getHeartPoint(t),
                mouseTarget: getMousePoint(i, numParticles),
                color: `hsl(${Math.random() * 30 + 340}, 80%, 60%)` // 偏粉红色系
            });
        }

        // --- 阶段2：跑酷小游戏 ---
        let player = { x: 200, y: 520, size: 30, speed: 5 };
        let obstacles = [];
        let score = 0;
        let gameSpeed = 3;
        let frameCount = 0;
        let keys = { ArrowLeft: false, ArrowRight: false };

        // 监听鼠标与点击
        canvas.addEventListener('mousemove', (e) => {
            const rect = canvas.getBoundingClientRect();
            mouseX = e.clientX - rect.left;
            mouseY = e.clientY - rect.top;
            
            if (gameState === 0) {
                // 简单的范围检测判断悬停
                const dist = Math.hypot(mouseX - centerX, mouseY - centerY);
                isHovering = dist < 120;
            }
        });

        canvas.addEventListener('mousedown', (e) => {
            if (gameState === 0 && isHovering) {
                // 点击老鼠进入游戏
                resetGame();
                gameState = 1;
            } else if (gameState === 2) {
                // 游戏结束点击重新开始
                resetGame();
                gameState = 1;
            }
        });

        // 监听触摸 (兼容移动端)
        canvas.addEventListener('touchstart', (e) => {
            const rect = canvas.getBoundingClientRect();
            const touchX = e.touches[0].clientX - rect.left;
            if (gameState === 0) {
                gameState = 1; resetGame();
            } else if (gameState === 1) {
                if (touchX < canvas.width / 2) keys.ArrowLeft = true;
                else keys.ArrowRight = true;
            } else if (gameState === 2) {
                gameState = 1; resetGame();
            }
            e.preventDefault();
        }, {passive: false});

        canvas.addEventListener('touchend', () => {
            keys.ArrowLeft = false;
            keys.ArrowRight = false;
        });

        // 监听键盘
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
            gameSpeed = 4;
            frameCount = 0;
            keys.ArrowLeft = false;
            keys.ArrowRight = false;
        }

        // --- 主循环渲染 ---
        function loop() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            if (gameState === 0) {
                // 渲染粒子动画
                const time = Date.now() / 300;
                // 心跳缩放效果
                const beatScale = isHovering ? 1 : 1 + 0.1 * Math.sin(time * 2);

                particles.forEach(p => {
                    let targetX, targetY;
                    if (isHovering) {
                        targetX = p.mouseTarget.x;
                        targetY = p.mouseTarget.y;
                        p.color = '#aaaaaa'; // 老鼠变成灰色
                    } else {
                        targetX = centerX + (p.heartTarget.x - centerX) * beatScale;
                        targetY = centerY + (p.heartTarget.y - centerY) * beatScale;
                        p.color = `hsl(${340}, 80%, 60%)`; // 恢复爱心颜色
                    }

                    // 缓动动画 (Lerp)
                    p.x += (targetX - p.x) * 0.1;
                    p.y += (targetY - p.y) * 0.1;

                    ctx.fillStyle = p.color;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, 2.5, 0, Math.PI * 2);
                    ctx.fill();
                });
                
                // 提示文字
                ctx.fillStyle = 'rgba(255,255,255,0.5)';
                ctx.font = '16px "Microsoft YaHei"';
                ctx.textAlign = 'center';
                ctx.fillText(isHovering ? '点击小老鼠开始游戏!' : '把鼠标移到爱心上', centerX, canvas.height - 40);

            } else if (gameState === 1) {
                // 跑酷游戏进行中
                // 1. 更新小狗位置
                if (keys.ArrowLeft) player.x -= player.speed;
                if (keys.ArrowRight) player.x += player.speed;
                // 边界限制
                if (player.x < 15) player.x = 15;
                if (player.x > canvas.width - 15) player.x = canvas.width - 15;

                // 2. 生成障碍物
                frameCount++;
                if (frameCount % Math.max(20, 60 - Math.floor(score/100)) === 0) {
                    obstacles.push({
                        x: Math.random() * (canvas.width - 40) + 20,
                        y: -30,
                        size: 25 + Math.random() * 20
                    });
                }

                // 3. 更新障碍物与碰撞检测
                for (let i = obstacles.length - 1; i >= 0; i--) {
                    let obs = obstacles[i];
                    obs.y += gameSpeed;

                    // 画障碍物 (用石头 emoji)
                    ctx.font = obs.size + "px Arial";
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';
                    ctx.fillText("🪨", obs.x, obs.y);

                    // 碰撞检测 (简单的圆/矩形包围盒距离检测)
                    const dist = Math.hypot(player.x - obs.x, player.y - obs.y);
                    if (dist < (player.size/2 + obs.size/2 - 10)) {
                        gameState = 2; // Game Over
                    }

                    if (obs.y > canvas.height + 50) {
                        obstacles.splice(i, 1);
                    }
                }

                // 4. 增加分数和难度
                score += 1;
                if (score % 500 === 0) gameSpeed += 0.5; // 随时间加速

                // 5. 画小狗
                ctx.font = "35px Arial";
                ctx.textAlign = 'center';
                ctx.textBaseline = 'middle';
                ctx.fillText("🐶", player.x, player.y);

                // 6. 显示分数
                ctx.fillStyle = '#fff';
                ctx.font = '20px "Microsoft YaHei"';
                ctx.textAlign = 'left';
                ctx.fillText(`跑酷距离: ${score} m`, 15, 30);

            } else if (gameState === 2) {
                // 游戏结束画面
                ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
                ctx.fillRect(0, 0, canvas.width, canvas.height);

                ctx.fillStyle = '#ff6b6b';
                ctx.font = 'bold 28px "Microsoft YaHei"';
                ctx.textAlign = 'center';
                ctx.fillText("小狗想吃青稞烤馍", centerX, centerY - 60);

                ctx.fillStyle = '#fff';
                ctx.font = '22px "Microsoft YaHei"';
                ctx.fillText(`本次冲刺距离: ${score} m`, centerX, centerY);

                ctx.fillStyle = '#4ecd81';
                ctx.font = 'bold 24px "Microsoft YaHei"';
                ctx.fillText("👉 点击任意处再来一次", centerX, centerY + 80);
            }

            requestAnimationFrame(loop);
        }

        // 启动循环
        loop();
    </script>
</body>
</html>
"""

# 在 Streamlit 中渲染 HTML
components.html(html_code, height=620)

st.markdown("""
### 💡 操作指南：
1. **主页面**：将鼠标放进黑色框内的爱心上，它会变化形状，点击即可进入游戏。
2. **跑酷游戏**：
   * **电脑端**：使用键盘的 `←` 和 `→` 键（或者 `A` 和 `D` 键）来左右移动小狗。
   * **手机端**：点击黑色画布的左半边或右半边来控制方向。
3. **目标**：努力躲避掉下来的石头，跑得越远越好！
""")