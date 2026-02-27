document.addEventListener('DOMContentLoaded', () => {
    const startBtn = document.getElementById('start-btn');
    const resetBtn = document.getElementById('reset-btn');
    const gameArea = document.getElementById('game-area');
    const targetNumber = document.getElementById('target-number');
    const scoreElement = document.getElementById('score');
    const timeElement = document.getElementById('time');
    const messageElement = document.getElementById('message');

    let score = 0;
    let timeLeft = 30;
    let gameInterval;
    let currentTarget;
    let gameActive = false;

    startBtn.addEventListener('click', startGame);
    resetBtn.addEventListener('click', resetGame);

    function startGame() {
        if (gameActive) return;
        gameActive = true;
        score = 0;
        timeLeft = 30;
        scoreElement.textContent = score;
        timeElement.textContent = timeLeft;
        messageElement.textContent = '';
        startBtn.disabled = true;
        resetBtn.disabled = false;
        generateNewRound();
        gameInterval = setInterval(updateTimer, 1000);
    }

    function resetGame() {
        gameActive = false;
        clearInterval(gameInterval);
        score = 0;
        timeLeft = 30;
        scoreElement.textContent = score;
        timeElement.textContent = timeLeft;
        targetNumber.textContent = '5';
        messageElement.textContent = '';
        startBtn.disabled = false;
        resetBtn.disabled = true;
        clearBubbles();
    }

    function updateTimer() {
        timeLeft--;
        timeElement.textContent = timeLeft;
        if (timeLeft <= 0) {
            endGame();
        }
    }

    function endGame() {
        gameActive = false;
        clearInterval(gameInterval);
        clearBubbles();
        messageElement.textContent = `Game Over! Final Score: ${score}`;
        startBtn.disabled = false;
        resetBtn.disabled = true;
    }

    function generateNewRound() {
        clearBubbles();
        currentTarget = Math.floor(Math.random() * 10) + 1; // 1-10
        targetNumber.textContent = currentTarget;
        const bubbleCount = 6;
        const numbers = [currentTarget];
        while (numbers.length < bubbleCount) {
            const num = Math.floor(Math.random() * 10) + 1;
            if (!numbers.includes(num)) {
                numbers.push(num);
            }
        }
        // Shuffle numbers
        for (let i = numbers.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [numbers[i], numbers[j]] = [numbers[j], numbers[i]];
        }
        // Create bubbles
        numbers.forEach(num => {
            const bubble = document.createElement('div');
            bubble.className = 'bubble';
            bubble.textContent = num;
            bubble.style.left = Math.random() * (gameArea.clientWidth - 60) + 'px';
            bubble.style.top = Math.random() * (gameArea.clientHeight - 60) + 'px';
            bubble.addEventListener('click', () => handleBubbleClick(num));
            gameArea.appendChild(bubble);
        });
    }

    function handleBubbleClick(num) {
        if (!gameActive) return;
        if (num === currentTarget) {
            score++;
            scoreElement.textContent = score;
            generateNewRound();
        } else {
            // Wrong bubble, maybe penalize or just continue
            messageElement.textContent = 'Wrong! Try again.';
            setTimeout(() => messageElement.textContent = '', 1000);
        }
    }

    function clearBubbles() {
        while (gameArea.firstChild) {
            gameArea.removeChild(gameArea.firstChild);
        }
    }
});