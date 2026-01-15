class ChatInterface {
    constructor() {
        console.log('🔧 Initializing ChatInterface...');
        
        // Get DOM elements with null checks
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.newChatBtn = document.getElementById('newChatBtn');
        
        // Debug: Check if elements exist
        console.log('🔧 Elements found:', {
            chatMessages: !!this.chatMessages,
            messageInput: !!this.messageInput,
            sendButton: !!this.sendButton,
            typingIndicator: !!this.typingIndicator,
            newChatBtn: !!this.newChatBtn
        });
        
        if (!this.chatMessages || !this.messageInput || !this.sendButton) {
            console.error('❌ Critical DOM elements missing!');
            return;
        }
        
        this.initializeEventListeners();
        this.showWelcomeMessage();
        console.log('✅ ChatInterface initialized successfully');
    }
    
    initializeEventListeners() {
        console.log('🔧 Setting up event listeners...');
        
        // Send message on button click
        this.sendButton.addEventListener('click', () => {
            console.log('🖱️ Send button clicked');
            this.sendMessage();
        });
        
        // Send message on Enter key
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                console.log('⌨️ Enter key pressed');
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // New chat button
        if (this.newChatBtn) {
            this.newChatBtn.addEventListener('click', () => {
                console.log('🔄 New chat button clicked');
                this.startNewChat();
            });
        }
        
        // Suggestion buttons
        const suggestionButtons = document.querySelectorAll('.suggestion-btn');
        console.log(`🔧 Found ${suggestionButtons.length} suggestion buttons`);
        
        suggestionButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const question = e.target.getAttribute('data-question');
                console.log(`💡 Suggestion clicked: ${question}`);
                this.messageInput.value = question;
                this.sendMessage();
            });
        });
        
        console.log('✅ Event listeners setup complete');
    }
    
    showWelcomeMessage() {
        const welcomeMessage = "Hello! I'm Raon-Raon, your AI travel companion! 🌍✈️ I can help you with destination recommendations, hotel suggestions, activities, travel tips, and more. Where would you like to explore today?";
        console.log('👋 Showing welcome message');
        this.addMessage(welcomeMessage, 'bot');
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        console.log(`📤 Sending message: "${message}"`);
        
        if (!message) {
            console.log('⚠️ Empty message, skipping');
            return;
        }
        
        // Add user message to chat
        this.addMessage(message, 'user');
        this.messageInput.value = '';
        this.updateSendButtonState();
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            console.log('📡 Making API request to /chat...');
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            console.log(`📡 Response status: ${response.status}`);
            const data = await response.json();
            console.log('📡 Response data:', data);
            
            this.hideTypingIndicator();
            
            if (data.reply) {
                console.log('🤖 Bot reply received');
                this.addMessage(data.reply, 'bot');
            } else {
                console.error('❌ No reply in response');
                this.addMessage("I apologize, but I'm having trouble responding right now. Please try again.", 'bot');
            }
            
        } catch (error) {
            console.error('❌ Error sending message:', error);
            this.hideTypingIndicator();
            this.addMessage("Sorry, I'm experiencing connection issues. Please check your internet connection and try again.", 'bot');
        }
    }
    
    addMessage(content, sender) {
        console.log(`💬 Adding ${sender} message:`, content.substring(0, 50) + '...');
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        // Format the message content
        const formattedContent = this.formatMessage(content);
        messageDiv.innerHTML = formattedContent;
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
        
        // Debug: Check if message is visible
        setTimeout(() => {
            const isVisible = messageDiv.offsetHeight > 0;
            console.log(`👀 Message visible: ${isVisible}`, messageDiv);
        }, 100);
    }
    
    formatMessage(content) {
        // Convert line breaks to <br>
        let formatted = content.replace(/\n/g, '<br>');
        
        // Format lists (basic formatting)
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
        
        return formatted;
    }
    
    showTypingIndicator() {
        console.log('⌨️ Showing typing indicator');
        if (this.typingIndicator) {
            this.typingIndicator.style.display = 'flex';
            this.scrollToBottom();
            this.updateSendButtonState();
        }
    }
    
    hideTypingIndicator() {
        console.log('💤 Hiding typing indicator');
        if (this.typingIndicator) {
            this.typingIndicator.style.display = 'none';
            this.updateSendButtonState();
        }
    }
    
    async startNewChat() {
        console.log('🔄 Starting new chat...');
        try {
            const response = await fetch('/new_chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });
            
            const data = await response.json();
            console.log('🔄 New chat response:', data);
            
            // Clear chat messages
            this.chatMessages.innerHTML = '';
            
            // Show new welcome message
            if (data.welcome_message) {
                this.addMessage(data.welcome_message, 'bot');
            } else {
                this.showWelcomeMessage();
            }
            
        } catch (error) {
            console.error('❌ Error starting new chat:', error);
        }
    }
    
    updateSendButtonState() {
        const hasText = this.messageInput.value.trim().length > 0;
        const isTyping = this.typingIndicator && this.typingIndicator.style.display === 'flex';
        
        this.sendButton.disabled = !hasText || isTyping;
        console.log(`🔘 Send button disabled: ${this.sendButton.disabled}`);
    }
    
    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 100);
    }
}

// Initialize chat interface when page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 DOM loaded, initializing chatbot...');
    new ChatInterface();
});

// Also log when script loads
console.log('📜 script.js loaded');