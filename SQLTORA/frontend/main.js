const API_BASE_URL = 'http://localhost:5000/api';

const sqlInput = document.getElementById('sql-input');
const processBtn = document.getElementById('process-btn');
const clearBtn = document.getElementById('clear-btn');
const schemaBtn = document.getElementById('schema-btn');
const loading = document.getElementById('loading');
const results = document.getElementById('results');

const tokensOutput = document.getElementById('tokens-output');
const parseTreeOutput = document.getElementById('parse-tree-output');
const astOutput = document.getElementById('ast-output');
const semanticOutput = document.getElementById('semantic-output');
const raOutput = document.getElementById('ra-output');

processBtn.addEventListener('click', processQuery);
clearBtn.addEventListener('click', clearQuery);

async function processQuery() {
    const query = sqlInput.value.trim();
    if (!query) return alert('Enter a query');
    
    loading.classList.remove('hidden');
    results.classList.add('hidden');
    
    try {
        const response = await fetch(`${API_BASE_URL}/process`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({query})
        });
        const data = await response.json();
        
        loading.classList.add('hidden');
        results.classList.remove('hidden');
        
        displayTokens(data.stages.tokenization.tokens);
        displayParseTree(data.stages.parsing);
        displayAST(data.stages.ast);
        displaySemantic(data.stages.semantic);
        displayRA(data.stages.relational_algebra);
        
        results.scrollIntoView({behavior: 'smooth'});
    } catch (error) {
        loading.classList.add('hidden');
        alert(`Error: ${error.message}`);
    }
}

function clearQuery() {
    sqlInput.value = '';
    results.classList.add('hidden');
    tokensOutput.innerHTML = '';
    parseTreeOutput.innerHTML = '';
    astOutput.innerHTML = '';
    semanticOutput.innerHTML = '';
    raOutput.innerHTML = '';
}

function displayTokens(tokens) {
    tokensOutput.innerHTML = tokens.map(t => `<div>[${t.type}] ${t.value}</div>`).join('');
}

function displayParseTree(tree) {
    parseTreeOutput.innerHTML = `<pre>${JSON.stringify(tree, null, 2)}</pre>`;
}

function displayAST(ast) {
    astOutput.innerHTML = `<pre>${JSON.stringify(ast, null, 2)}</pre>`;
}

function displaySemantic(semantic) {
    if (semantic.valid) {
        semanticOutput.innerHTML = '<span class="status-success">Valid</span>';
    } else {
        semanticOutput.innerHTML = `<div class="error">Errors: ${semantic.errors.join('<br>')}</div>`;
    }
}

function displayRA(ra) {
    raOutput.innerHTML = `
        <div class="ra-expression">${ra.expression}</div>
        <div class="ra-description">${ra.description}</div>
        <div class="ra-operations">
            ${ra.tree.map(op => `<div><strong>${op.symbol}</strong> ${op.operation}: ${op.details}</div>`).join('')}
        </div>
    `;
}