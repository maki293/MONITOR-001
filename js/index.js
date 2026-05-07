function atualizarMonitor1() {
        // Ler da chave correta: 'esteira_principal'
        const carrocerias = JSON.parse(localStorage.getItem('esteira_principal')) || [];
        
        console.log("Monitor 1 - Carrocerias na esteira:", carrocerias);
        
        // Atualizar cada slot 1 A 12
        for (let i = 0; i <= 11; i++) {
            const modeloElement = document.getElementById(`modelo${i}`);
            const corElement = document.getElementById(`cor${i}`);
            
            if (i < carrocerias.length && carrocerias[i]) {
                const carro = carrocerias[i];
                const modelo = carro.modelo ? carro.modelo.toUpperCase() : '---';
                const cor = carro.cor ? carro.cor.charAt(0).toUpperCase() + carro.cor.slice(1) : '---';
                
                if (modeloElement) modeloElement.textContent = modelo;
                if (corElement) corElement.textContent = cor;
            } else {
                if (modeloElement) modeloElement.textContent = '---';
                if (corElement) corElement.textContent = '---';
            }
        }
        
        // Destacar a primeira carroceria verde
        const primeiraDiv = document.getElementById('carroceria0');
        if (primeiraDiv && carrocerias.length > 0) {
            primeiraDiv.style.backgroundColor = '#b4f070';
            primeiraDiv.style.animation = 'piscarTop 1s infinite';
        } else if (primeiraDiv) {
            primeiraDiv.style.backgroundColor = '#fcfbc9';
            primeiraDiv.style.animation = 'none';
        }
    }
    
    document.addEventListener('DOMContentLoaded', atualizarMonitor1);
    window.addEventListener('storage', (e) => {
        if (e.key === 'esteira_principal') atualizarMonitor1();
    });
    setInterval(atualizarMonitor1, 1000);