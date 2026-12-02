document.addEventListener("DOMContentLoaded", carregarHistorico);

function formatarNumero(valor) {
    return valor.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

async function carregarHistorico() {
    const corpo = document.getElementById("corpoHistorico");
    const vazio = document.getElementById("historicoVazio");

    let terrenos;
    try {
        const resposta = await fetch("/api/terrenos");
        if (resposta.status === 401) {
            window.location.href = "/login";
            return;
        }
        terrenos = await resposta.json();
        if (!resposta.ok) throw new Error(terrenos.erro || "Erro ao carregar o histórico.");
    } catch (erro) {
        vazio.innerText = erro.message;
        vazio.style.display = "block";
        return;
    }

    corpo.innerHTML = "";
    vazio.style.display = terrenos.length === 0 ? "block" : "none";

    terrenos.forEach(function (terreno) {
        const linha = document.createElement("tr");

        [
            terreno.criadoEm,
            terreno.vertices.length + " pontos",
            formatarNumero(terreno.areaTotal) + " m²",
            formatarNumero(terreno.areaConstruivel) + " m²"
        ].forEach(function (texto) {
            const celula = document.createElement("td");
            celula.textContent = texto;
            linha.appendChild(celula);
        });

        const celulaAcao = document.createElement("td");
        const botaoExcluir = document.createElement("button");
        botaoExcluir.type = "button";
        botaoExcluir.className = "botaoExcluir";
        botaoExcluir.textContent = "Excluir";
        botaoExcluir.addEventListener("click", async function () {
            if (!confirm("Excluir este terreno do histórico?")) return;
            const resposta = await fetch("/api/terrenos/" + terreno.id, { method: "DELETE" });
            if (resposta.ok) {
                carregarHistorico();
            } else {
                alert("Não foi possível excluir.");
            }
        });
        const linkRobo = document.createElement("a");
        linkRobo.className = "botaoRobo";
        linkRobo.href = "/api/terrenos/" + terreno.id + "/robo";
        linkRobo.setAttribute("download", "trajeto.json");
        linkRobo.textContent = "Baixar p/ robô";
        linkRobo.title = "Salve o arquivo trajeto.json dentro da pasta ROBO e envie para o EV3";
        celulaAcao.appendChild(linkRobo);

        celulaAcao.appendChild(botaoExcluir);
        linha.appendChild(celulaAcao);

        corpo.appendChild(linha);
    });
}
