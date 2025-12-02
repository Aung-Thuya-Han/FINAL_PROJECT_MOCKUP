document.getElementById("popup").classList.add("hidden");



let places = [];
let events = [];
let game = {};

const grid = document.getElementById("grid");
const popup = document.getElementById("popup");
const popupContent = document.getElementById("popup-content");

function showPopup(html) {
    popupContent.innerHTML = html;
    popup.classList.remove("hidden");
}

function closePopup() {
    popup.classList.add("hidden");
}

function loadData() {
    return Promise.all([
        fetch("places.json").then(r => r.json()),
        fetch("events.json").then(r => r.json()),
        fetch("game.json").then(r => r.json())
    ]).then(([p, e, g]) => {
        places = p;
        events = e;
        game = g;
        renderGrid();
        updateStatusBar();
    });
}

function renderGrid() {
    console.log("renderGrid called");
    console.log("places array:", places);

    grid.innerHTML = "";

    places.forEach((place, index) => {
        console.log("Rendering place index:", index, place);

        let box = document.createElement("div");
        box.classList.add("place");

        box.textContent = place.name;

        if (place.id === game.current_place_id) {
            box.classList.add("current");
        }

        box.onclick = () => {
            console.log("Clicked:", place);
            attemptMove(place);
        };

        grid.appendChild(box);
    });
}



function updateStatusBar() {
    document.getElementById("energy").textContent = "Energy: " + game.energy.toFixed(1);
    document.getElementById("money").textContent = "Money: " + game.money;

    let currentPlace = places.find(p => p.id === game.current_place_id);
    document.getElementById("location").textContent =
        "Location: " + currentPlace.name;
}


function distance(a, b) {
    return Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2);
}

function attemptMove(place) {
    if (place.id === game.current_place_id) return;

    let current = places.find(p => p.id === game.current_place_id);
    let dist = distance(current, place);

    if (dist > game.energy) {
        showPopup(`
            <p>Not enough energy!</p>
            <button id="ok-btn">OK</button>
        `);
        document.getElementById("ok-btn").onclick = closePopup;
        return;
    }

    showPopup(`
        <p>Do you want to go to ${place.name}? It will cost ${dist.toFixed(1)} energy.</p>
        <button id="yes-move">YES</button>
        <button id="no-move">NO</button>
    `);

    document.getElementById("yes-move").onclick = () => {
        confirmMove(place.id, dist);
    };

    document.getElementById("no-move").onclick = closePopup;
}

function confirmMove(placeId, cost) {
    closePopup();
    game.energy -= cost;
    game.current_place_id = placeId;

    updateStatusBar();

    // WIN CHECK BEFORE ANY EVENTS
    if (game.key_found && game.current_place_id === 1) {
        showPopup(`
            <p>You are home with the hidden key!<br>You Win!!!</p>
            <button id="restart-btn">Restart</button>
            <button id="quit-btn">Quit</button>
        `);

        document.getElementById("restart-btn").onclick = () => location.reload();
        document.getElementById("quit-btn").onclick = () => window.close();
        return;
    }

    checkEvent(placeId);
    renderGrid();
}



function checkEvent(placeId) {

    let eventIndex = events.findIndex(e => e.place_id === placeId);
    if (eventIndex === -1) return;

    let event = events[eventIndex];

    // remove event so it doesn't repeat
    events.splice(eventIndex, 1);

    if (event.is_bully) {
        let lost = Math.floor(game.money / 2);
        game.money -= lost;
        showPopup(`<p>Bully steals half your money (-${lost}$)</p>
                   <button onclick="closePopup()">OK</button>`);
    }
    else if (event.is_key) {
        game.key_found = true;
        showPopup(`<p>You found the hidden key! Now go home.</p>
                   <button onclick="closePopup()">OK</button>`);
    }
    else {
        game.money += event.money_change;
        game.energy += event.energy_change;
        showPopup(`<p>${event.event}</p>
                   <button onclick="closePopup()">OK</button>`);
    }

    updateStatusBar();

    if (game.key_found && game.current_place_id === 1) {
    showPopup(`
        <p>You are home with the hidden key!<br>You Win!!!</p>
        <button id="restart-btn">Restart</button>
        <button id="quit-btn">Quit</button>
    `);

    document.getElementById("restart-btn").onclick = () => location.reload();
    document.getElementById("quit-btn").onclick = () => window.close();
    return;
    }

}


document.getElementById("buy-energy-btn").onclick = () => {
    showPopup(`
        <p>Buy energy? <br>1$ = 2 energy</p>
        <input id="buy-amount" type="number" min="1" placeholder="Enter dollars..." />
        <br><br>
        <button id="buy-yes">Buy</button>
        <button id="buy-no">Cancel</button>
    `);

    document.getElementById("buy-no").onclick = closePopup;

    document.getElementById("buy-yes").onclick = () => {
        let amount = parseInt(document.getElementById("buy-amount").value);

        if (isNaN(amount) || amount <= 0) {
            popupContent.innerHTML = `
                <p>Please enter a valid number.</p>
                <button onclick="closePopup()">OK</button>
            `;
            return;
        }

        if (amount > game.money) {
            popupContent.innerHTML = `
                <p>You don't have enough money!</p>
                <button onclick="closePopup()">OK</button>
            `;
            return;
        }

        // Apply conversion
        game.money -= amount;
        game.energy += amount * 2;

        updateStatusBar();
        closePopup();
    };
};


document.getElementById("start-btn").onclick = () => {
    document.getElementById("start-screen").classList.add("hidden");
    document.getElementById("game-screen").classList.remove("hidden");
    loadData();
};
