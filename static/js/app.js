const formularioProduto = document.getElementById("form-produto");

if (formularioProduto) {
    const listaProdutos = document.getElementById("lista-produtos");
    const mensagemLista = document.getElementById("mensagem-lista");
    const mensagemProduto = document.getElementById("mensagem-produto");

    async function carregarProdutos() {
        mensagemLista.textContent = "Carregando produtos...";
        mensagemLista.className = "mensagem";

        try {
            const resposta = await fetch("/produtos");
            const produtos = await resposta.json();

            if (!resposta.ok) {
                mensagemLista.textContent = produtos.erro || "Não foi possível carregar os produtos.";
                mensagemLista.className = "mensagem erro";
                return;
            }

            listaProdutos.textContent = "";

            if (produtos.length === 0) {
                mensagemLista.textContent = "Ainda não há produtos cadastrados.";
                return;
            }

            mensagemLista.textContent = "";

            for (const produto of produtos) {
                const item = document.createElement("li");
                const titulo = document.createElement("h3");
                const descricao = document.createElement("p");
                const preco = document.createElement("p");
                const estoque = document.createElement("p");

                item.className = "produto";
                titulo.textContent = produto.titulo;
                descricao.textContent = produto.descricao || "Sem descrição.";
                preco.textContent = "Preço: R$ " + produto.preco;
                estoque.textContent = "Estoque: " + produto.estoque;

                item.appendChild(titulo);
                item.appendChild(descricao);
                item.appendChild(preco);
                item.appendChild(estoque);
                listaProdutos.appendChild(item);
            }
        } catch (erro) {
            mensagemLista.textContent = "Não foi possível conectar à API de produtos.";
            mensagemLista.className = "mensagem erro";
        }
    }

    formularioProduto.addEventListener("submit", async function (evento) {
        evento.preventDefault();
        mensagemProduto.textContent = "Salvando produto...";
        mensagemProduto.className = "mensagem";

        const dados = {
            nome: formularioProduto.nome.value,
            descricao: formularioProduto.descricao.value,
            preco: formularioProduto.preco.value,
            estoque: formularioProduto.estoque.value
        };

        try {
            const resposta = await fetch("/produtos", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(dados)
            });
            const resultado = await resposta.json();

            if (!resposta.ok) {
                mensagemProduto.textContent = resultado.erro || "Não foi possível salvar o produto.";
                mensagemProduto.className = "mensagem erro";
                return;
            }

            mensagemProduto.textContent = "Produto cadastrado com sucesso.";
            mensagemProduto.className = "mensagem sucesso";
            formularioProduto.reset();
            await carregarProdutos();
        } catch (erro) {
            mensagemProduto.textContent = "Não foi possível conectar à API de produtos.";
            mensagemProduto.className = "mensagem erro";
        }
    });

    carregarProdutos();
}