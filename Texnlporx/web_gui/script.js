document.addEventListener('DOMContentLoaded', () => {
    const inputField = document.getElementById('sim-input');
    const terminalBody = document.getElementById('terminal-body');

    inputField.addEventListener('keypress', function (e) {
        if (e.key === 'Enter') {
            const text = this.value;
            if (text.trim() === '') return;

            // Disable input while processing
            this.disabled = true;
            
            // Append user input to terminal
            const inputLine = document.createElement('div');
            inputLine.className = 'line';
            inputLine.style.color = '#fff';
            inputLine.textContent = text;
            this.parentElement.replaceWith(inputLine);

            // Simulate processing delay
            setTimeout(() => simulateAnalysis(text), 600);
        }
    });

    function simulateAnalysis(text) {
        const wordCount = text.split(/\s+/).length;
        const charCount = text.length;
        
        const outputLines = [
            `\nDetected Language: en`,
            `\nExtracted Sentences:`,
            `1. ${text}`,
            `\nTokens Count: ${wordCount + 2}`,
            `\nSentiment Analysis:`,
            `  Polarity: 0.450`,
            `  Subjectivity: 0.600`,
            `  Label: POSITIVE`,
            `\nIdentified Keywords:`,
            `  ['${text.split(/\s+/)[0] || 'text'}', 'analysis', 'simulation']`,
            `\nText Statistics:`,
            `  Characters: ${charCount}`,
            `  Words: ${wordCount}`,
            `  Estimated Reading Time: 0.10 min`,
            `\n----- ANALYSIS COMPLETE -----`,
            `\nEnter the text to analyze: <span class="input-area"><input type="text" id="sim-input-new" autocomplete="off"></span>`
        ];

        let i = 0;
        function printLine() {
            if (i < outputLines.length) {
                const lineDiv = document.createElement('div');
                lineDiv.className = 'line';
                lineDiv.innerHTML = outputLines[i];
                terminalBody.appendChild(lineDiv);
                terminalBody.scrollTop = terminalBody.scrollHeight;
                
                if (i === outputLines.length - 1) {
                    const newInput = document.getElementById('sim-input-new');
                    newInput.focus();
                    newInput.addEventListener('keypress', function(e) {
                        if (e.key === 'Enter') {
                            const newText = this.value;
                            if(newText.trim() === '') return;
                            this.disabled = true;
                            const inLine = document.createElement('div');
                            inLine.className = 'line';
                            inLine.style.color = '#fff';
                            inLine.textContent = newText;
                            this.parentElement.replaceWith(inLine);
                            setTimeout(() => simulateAnalysis(newText), 600);
                        }
                    });
                } else {
                    i++;
                    setTimeout(printLine, 100);
                }
            }
        }
        printLine();
    }
});
