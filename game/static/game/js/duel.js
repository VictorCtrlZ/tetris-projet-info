const canvas = document.getElementById("tetris");
const ctx = canvas.getContext("2d");

const opponentCanvas = document.getElementById("opponent");
const opponentCtx = opponentCanvas.getContext("2d");

const cellSize = 25;
const opponentCellSize = 15;

canvas.width = 10 * cellSize;
canvas.height = 20 * cellSize;
opponentCanvas.width = 10 * opponentCellSize;
opponentCanvas.height = 20 * opponentCellSize;

let gameInterval;

const room = prompt("Nom de la salle (lettres et chiffres) :");
const socket = new WebSocket("ws://" + location.host + "/ws/duel/" + room + "/");


function drawGame(context, size, game) {
    context.clearRect(0, 0, 10 * size, 20 * size);
    context.strokeStyle = "black";

    // Board and pieces that are already on the board
    for (let y = 0; y < game.board.length; y++) {
        for (let x = 0; x < game.board[y].length; x++) {
            if (game.board[y][x] != 0) {
                context.fillStyle = game.board[y][x];
                context.fillRect(x * size, y * size, size, size);
            }
            context.strokeRect(x * size, y * size, size, size);
        }
    }

    // The falling piece
    context.fillStyle = game.currentColor;
    for (let i = 0; i < game.cells.length; i++) {
        let x = game.cells[i][0];
        let y = game.cells[i][1];
        context.fillRect(x * size, y * size, size, size);
        context.strokeRect(x * size, y * size, size, size);
    }
}

function endGame(text) {
    clearInterval(gameInterval);
    document.getElementById("result").textContent = text;
    document.getElementById("game-over").style.display = "flex";
}


// Connexion ouverte : on fait avancer la partie toutes les 50 ms, comme en solo
socket.onopen = () => {
    gameInterval = setInterval(() => socket.send("tick"), 50);
};

socket.onclose = () => {
    clearInterval(gameInterval);
    document.getElementById("status").textContent = "Déconnecté (salle pleine ?)";
};

// Réponse du serveur
socket.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.status === "waiting") {
        document.getElementById("status").textContent = "En attente d'un adversaire...";
        return;
    }
    if (data.status === "left") {
        endGame("L'adversaire est parti");
        return;
    }

    document.getElementById("status").textContent = "";
    drawGame(ctx, cellSize, data.me);
    drawGame(opponentCtx, opponentCellSize, data.opponent);
    document.getElementById("score").textContent = data.me.score;
    document.getElementById("opponent-score").textContent = data.opponent.score;

    if (data.me.gameOver && data.opponent.gameOver) {
        endGame("Égalité");
    } else if (data.me.gameOver) {
        endGame("Perdu");
    } else if (data.opponent.gameOver) {
        endGame("Gagné !");
    }
};


document.addEventListener("keydown", (event) => {
    if (event.key === "ArrowUp") {
        socket.send("rotate");
    }
    if (event.key === "ArrowLeft") {
        socket.send("left");
    }
    if (event.key === "ArrowRight") {
        socket.send("right");
    }
    if (event.key === "ArrowDown") {
        socket.send("fastOn");
    }
});

document.addEventListener("keyup", (event) => {
    if (event.key === "ArrowDown") {
        socket.send("fastOff");
    }
});
