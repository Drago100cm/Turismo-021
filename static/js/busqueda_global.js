// static/js/busqueda_global.js
class BusquedaGlobal {
    constructor(options = {}) {
        this.defaultOptions = {
            selector: '.tabla-busqueda-global',
            inputSelector: '.input-busqueda-global',
            loadingText: 'Buscando...',
            noResultsText: 'No se encontraron resultados',
            searchDelay: 300
        };
        
        this.options = { ...this.defaultOptions, ...options };
        this.timeout = null;
        this.init();
    }

    init() {
        this.bindEvents();
    }

    bindEvents() {
        // Buscar en todas las tablas con la clase especificada
        document.addEventListener('input', (e) => {
            if (e.target.matches(this.options.inputSelector)) {
                this.handleSearch(e.target);
            }
        });

        // También buscar al presionar Enter
        document.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && e.target.matches(this.options.inputSelector)) {
                this.handleSearch(e.target);
            }
        });
    }

    handleSearch(input) {
        clearTimeout(this.timeout);
        
        this.timeout = setTimeout(() => {
            const searchTerm = input.value.toLowerCase().trim();
            const tabla = this.findTable(input);
            
            if (!tabla) return;

            this.buscarEnTabla(tabla, searchTerm);
        }, this.options.searchDelay);
    }

    findTable(input) {
        // Buscar la tabla más cercana con la clase de búsqueda global
        return input.closest(this.options.selector) || 
               document.querySelector(this.options.selector);
    }

    buscarEnTabla(tabla, searchTerm) {
        const filas = tabla.querySelectorAll('tbody tr');
        let resultadosEncontrados = 0;

        filas.forEach(fila => {
            const celdas = fila.querySelectorAll('td');
            let encontrado = false;

            // Buscar en todas las celdas excepto la última (acciones)
            for (let i = 0; i < celdas.length - 1; i++) {
                const textoCelda = celdas[i].textContent.toLowerCase().trim();
                if (textoCelda.includes(searchTerm)) {
                    encontrado = true;
                    break;
                }
            }

            if (encontrado || searchTerm === '') {
                fila.style.display = '';
                resultadosEncontrados++;
            } else {
                fila.style.display = 'none';
            }
        });

        this.mostrarResultados(tabla, resultadosEncontrados, searchTerm);
    }

    mostrarResultados(tabla, cantidad, searchTerm) {
        let contador = tabla.querySelector('.contador-resultados');
        
        if (!contador) {
            contador = document.createElement('div');
            contador.className = 'contador-resultados alert alert-info mt-3';
            tabla.parentNode.insertBefore(contador, tabla.nextSibling);
        }

        if (searchTerm === '') {
            contador.style.display = 'none';
        } else {
            contador.style.display = 'block';
            contador.innerHTML = `
                <i class="fas fa-search me-2"></i>
                Se encontraron <strong>${cantidad}</strong> resultado${cantidad !== 1 ? 's' : ''} 
                para "<strong>${searchTerm}</strong>"
                ${cantidad === 0 ? ` - <span class="text-muted">${this.options.noResultsText}</span>` : ''}
            `;
            
            if (cantidad === 0) {
                contador.className = 'contador-resultados alert alert-warning mt-3';
            } else {
                contador.className = 'contador-resultados alert alert-info mt-3';
            }
        }
    }

    // Método para búsqueda avanzada por columnas específicas
    buscarPorColumnas(tabla, searchTerm, columnIndices = []) {
        const filas = tabla.querySelectorAll('tbody tr');
        let resultadosEncontrados = 0;

        filas.forEach(fila => {
            const celdas = fila.querySelectorAll('td');
            let encontrado = false;

            if (columnIndices.length === 0) {
                // Buscar en todas las columnas
                for (let i = 0; i < celdas.length - 1; i++) {
                    if (this.buscarEnCelda(celdas[i], searchTerm)) {
                        encontrado = true;
                        break;
                    }
                }
            } else {
                // Buscar solo en columnas específicas
                columnIndices.forEach(index => {
                    if (index < celdas.length && this.buscarEnCelda(celdas[index], searchTerm)) {
                        encontrado = true;
                    }
                });
            }

            if (encontrado || searchTerm === '') {
                fila.style.display = '';
                resultadosEncontrados++;
            } else {
                fila.style.display = 'none';
            }
        });

        this.mostrarResultados(tabla, resultadosEncontrados, searchTerm);
    }

    buscarEnCelda(celda, searchTerm) {
        return celda.textContent.toLowerCase().trim().includes(searchTerm);
    }

    // Limpiar búsqueda
    limpiarBusqueda(input) {
        input.value = '';
        const tabla = this.findTable(input);
        if (tabla) {
            this.buscarEnTabla(tabla, '');
        }
    }
}

// Inicialización automática cuando el DOM está listo
document.addEventListener('DOMContentLoaded', function() {
    window.busquedaGlobal = new BusquedaGlobal();
});

// Función helper para inicializar búsqueda en una tabla específica
function inicializarBusquedaTabla(tablaId, options = {}) {
    const tabla = document.getElementById(tablaId);
    if (tabla) {
        tabla.classList.add('tabla-busqueda-global');
        return new BusquedaGlobal(options);
    }
    return null;
}