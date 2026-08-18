async function loadAccounts() {

    const response = await fetch("/accounts/");

    const accounts = await response.json();

    document.getElementById("totalAccounts").innerText = accounts.length;

    let connected = 0;
    let disconnected = 0;

    const table = document.getElementById("accountsTable");

    table.innerHTML = "";

    accounts.forEach(account => {

        if (account.status === "Connected")
            connected++;
        else
            disconnected++;

        table.innerHTML += 
            <tr>
                <td>${account.id}</td>
                <td>${account.phone}</td>
                <td>${account.session_name}</td>
                <td>${account.status}</td>
            </tr>
        ;
    });

    document.getElementById("connected").innerText = connected;
    document.getElementById("disconnected").innerText = disconnected;
}

loadAccounts();

setInterval(loadAccounts, 5000);