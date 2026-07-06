// ==========================================================================
// STATE MANAGEMENT & DOM SELECTORS
// ==========================================================================

let socket = null;
let username = "";
let activeChannel = "general";
let isReconnecting = false;
let reconnectTimer = null;
let typingTimeout = null;
let isTypingActive = false;

// Channel Descriptions mapping
const channelDescriptions = {
    "general": "Welcome to #general! This is the main lounge for conversation.",
    "lounge": "A relaxed place for off-topic talk, jokes, and watercooler chat.",
    "kareem-bot": "Type @Kareem followed by a prompt here to query the assistant bot."
};

// State mapping
const unreadCounts = { "general": 0, "lounge": 0, "kareem-bot": 0 };
let currentOnlineUsers = []; // Stores user objects: {username, online, last_seen}
let activeTypingUsers = new Set(); // Tracks users currently typing in active channel

// DOM Selectors
const loginScreen = document.getElementById("loginScreen");
const chatContainer = document.getElementById("chatContainer");
const sidebarOverlay = document.getElementById("sidebarOverlay");

const usernameInput = document.getElementById("usernameInput");
const joinBtn = document.getElementById("joinBtn");
const loginError = document.getElementById("loginError");

const messagesBoard = document.getElementById("messagesBoard");
const messagesContainer = document.getElementById("messagesContainer");
const emptyState = document.getElementById("emptyState");
const typingIndicator = document.getElementById("typingIndicator");

const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");

const channelsSidebar = document.getElementById("channelsSidebar");
const membersSidebar = document.getElementById("membersSidebar");
const activeChannelName = document.getElementById("activeChannelName");
const activeChannelDesc = document.getElementById("activeChannelDesc");

const currentUserAvatar = document.getElementById("currentUserAvatar");
const currentUsername = document.getElementById("currentUsername");

const onlineMembersList = document.getElementById("onlineMembersList");
const offlineMembersList = document.getElementById("offlineMembersList");
const onlineCount = document.getElementById("onlineCount");
const offlineCount = document.getElementById("offlineCount");

const connectionStatus = document.getElementById("connectionStatus");
const logoutBtn = document.getElementById("logoutBtn");

const toggleChannelsBtn = document.getElementById("toggleChannelsBtn");
const toggleMembersBtn = document.getElementById("toggleMembersBtn");

// ==========================================================================
// AVATAR GENERATION (Hashed stable colors)
// ==========================================================================

function getAvatarColor(name) {
    const colors = [
        "#5865F2", "#23a55a", "#f0b232", "#f23f43", 
        "#eb459e", "#99aab5", "#1abc9c", "#2ecc71", 
        "#3498db", "#9b59b6", "#e67e22", "#e74c3c"
    ];
    let hash = 0;
    for (let i = 0; i < name.length; i++) {
        hash = name.charCodeAt(i) + ((hash << 5) - hash);
    }
    const index = Math.abs(hash) % colors.length;
    return colors[index];
}

function createAvatarHTML(name, sizeClass = "") {
    const cleanName = name.replace(/🤖\s*/g, ""); // Clean bot icon for letters
    const initial = cleanName ? cleanName.charAt(0).toUpperCase() : "?";
    const bgColor = getAvatarColor(name);
    return `<div class="avatar ${sizeClass}" style="background-color: ${bgColor}" title="${name}">${initial}</div>`;
}

// ==========================================================================
// WEBSOCKET LIFECYCLE & RECONNECTION
// ==========================================================================

function connectWebSocket(selectedUsername) {
    const wsUrl = `ws://localhost:8000/ws/${encodeURIComponent(selectedUsername)}`;
    socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        isReconnecting = false;
        clearTimeout(reconnectTimer);
        updateConnectionIndicator("connected");
        
        // Clear login errors if connection starts successfully
        loginError.textContent = "";
        loginError.classList.remove("shake-anim");
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        handleSocketMessage(data);
    };

    socket.onclose = (event) => {
        updateConnectionIndicator("disconnected");
        disableChatInputs();

        // If username is set, it means we logged in successfully and then disconnected. 
        // We should initiate auto-reconnect backoff loop.
        if (username) {
            triggerReconnection();
        }
    };

    socket.onerror = (err) => {
        console.error("WebSocket error:", err);
        socket.close();
    };
}

function triggerReconnection() {
    if (isReconnecting) return;
    isReconnecting = true;
    updateConnectionIndicator("reconnecting");
    
    // Attempt reconnection after 3 seconds
    reconnectTimer = setTimeout(() => {
        console.log("Attempting to reconnect...");
        connectWebSocket(username);
    }, 3000);
}

function updateConnectionIndicator(status) {
    connectionStatus.className = `connection-status ${status}`;
    const pulseDot = connectionStatus.querySelector(".status-pulse-dot");
    const label = connectionStatus.querySelector(".status-label");

    if (status === "connected") {
        label.textContent = "Connected";
        enableChatInputs();
    } else if (status === "reconnecting") {
        label.textContent = "Reconnecting...";
    } else {
        label.textContent = "Disconnected";
    }
}

function enableChatInputs() {
    if (!username) return; // Don't enable inputs if login isn't finalized
    messageInput.disabled = false;
    sendBtn.disabled = false;
    messageInput.placeholder = `Message #${activeChannel}`;
}

function disableChatInputs() {
    messageInput.disabled = true;
    sendBtn.disabled = true;
    messageInput.placeholder = "Connecting to server...";
}

// ==========================================================================
// INCOMING MESSAGE ROUTER
// ==========================================================================

function handleSocketMessage(data) {
    switch (data.type) {
        case "error":
            handleLoginError(data.message);
            break;
            
        case "history":
            handleHistoryPayload(data);
            break;
            
        case "message":
            handleMessagePayload(data);
            break;
            
        case "system":
            handleSystemPayload(data);
            break;
            
        case "online_users":
            handleOnlineUsersPayload(data.users);
            break;
            
        case "typing":
            handleTypingPayload(data);
            break;
            
        case "stop_typing":
            handleStopTypingPayload(data);
            break;
            
        default:
            console.warn("Unknown socket event type:", data.type);
    }
}

// ==========================================================================
// SOCKET EVENT HANDLERS
// ==========================================================================

function handleLoginError(message) {
    username = ""; // Clear username state
    socket.close();
    
    // Show error with shake animation on login card
    loginError.textContent = message;
    loginError.classList.add("shake-anim");
    setTimeout(() => {
        loginError.classList.remove("shake-anim");
    }, 500);

    // Keep inputs disabled on login Screen
    loginScreen.classList.remove("hidden");
    chatContainer.classList.add("hidden");
}

function handleHistoryPayload(data) {
    // Only verify channel matches active channel
    if (data.channel !== activeChannel) return;

    // Transition Screen (only if user is not already logged in)
    if (!username) {
        username = usernameInput.value.trim();
        loginScreen.classList.add("hidden");
        chatContainer.classList.remove("hidden");
        
        // Build self profile panel
        currentUserAvatar.innerHTML = createAvatarHTML(username);
        currentUsername.textContent = username;
        
        // NOW username is set — unlock the message input
        enableChatInputs();
        
        // Auto focus main chat input
        messageInput.focus();
    }

    // Clean and render messages history
    messagesContainer.innerHTML = "";
    activeTypingUsers.clear();
    updateTypingIndicatorUI();

    if (!data.messages || data.messages.length === 0) {
        emptyState.classList.remove("hidden");
    } else {
        emptyState.classList.add("hidden");
        data.messages.forEach(msg => {
            renderMessageBubble(msg.username, msg.message, msg.timestamp);
        });
    }
    scrollMessagesToBottom();
}

function handleMessagePayload(data) {
    if (data.channel === activeChannel) {
        emptyState.classList.add("hidden");
        renderMessageBubble(data.username, data.message, data.timestamp);
        
        // If a user sent a message, remove them from typing
        if (activeTypingUsers.has(data.username)) {
            activeTypingUsers.delete(data.username);
            updateTypingIndicatorUI();
        }
        
        scrollMessagesToBottom();
    } else {
        // Increment unread count for the channel
        if (unreadCounts.hasOwnProperty(data.channel)) {
            unreadCounts[data.channel]++;
            updateChannelBadgeUI(data.channel);
        }
    }
}

function handleSystemPayload(data) {
    // Show system alerts in general channel by default or active channel
    if (data.channel === activeChannel || activeChannel === "general") {
        emptyState.classList.add("hidden");
        renderSystemAlert(data.message);
        scrollMessagesToBottom();
    }
}

function handleOnlineUsersPayload(users) {
    currentOnlineUsers = users;
    updateMembersSidebarUI();
}

function handleTypingPayload(data) {
    if (data.channel === activeChannel && data.username !== username) {
        activeTypingUsers.add(data.username);
        updateTypingIndicatorUI();
    }
}

function handleStopTypingPayload(data) {
    if (data.channel === activeChannel && data.username !== username) {
        activeTypingUsers.delete(data.username);
        updateTypingIndicatorUI();
    }
}

// ==========================================================================
// RENDERING FUNCTIONS (UI Update Methods)
// ==========================================================================

function renderMessageBubble(sender, content, timestamp) {
    const isSelf = sender === username;
    const isBot = sender.includes("🤖");
    
    // Create elements
    const wrapper = document.createElement("div");
    wrapper.className = `message-wrapper ${isSelf ? "self" : "other"}`;
    
    const formattedTime = formatTimestamp(timestamp);

    wrapper.innerHTML = `
        <div class="message-avatar">
            ${createAvatarHTML(sender)}
        </div>
        <div class="message-bubble">
            <div class="message-bubble-header">
                <span class="message-sender ${isBot ? "bot" : ""}">${sender}</span>
                <span class="message-time">${formattedTime}</span>
            </div>
            <div class="message-body">${escapeHTML(content)}</div>
        </div>
    `;
    
    messagesContainer.appendChild(wrapper);
}

function renderSystemAlert(message) {
    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper system";
    wrapper.innerHTML = `<div class="system-message-card">${escapeHTML(message)}</div>`;
    messagesContainer.appendChild(wrapper);
}

function updateMembersSidebarUI() {
    onlineMembersList.innerHTML = "";
    offlineMembersList.innerHTML = "";

    let onlineCountVal = 0;
    let offlineCountVal = 0;

    currentOnlineUsers.forEach(user => {
        const isSelf = user.username === username;
        const isBot = user.username.includes("🤖");
        const statusClass = user.online ? "online" : "offline";

        const card = document.createElement("div");
        card.className = "member-card";
        
        let detailText = "";
        if (!user.online && user.last_seen) {
            detailText = `<span class="member-last-seen">Seen: ${formatRelativeTime(user.last_seen)}</span>`;
        } else if (user.online) {
            detailText = `<span class="member-last-seen" style="color: var(--status-green)">Active now</span>`;
        }

        card.innerHTML = `
            <div class="member-avatar-wrapper">
                ${createAvatarHTML(user.username)}
                <span class="status-indicator ${statusClass}"></span>
            </div>
            <div class="member-details">
                <span class="member-name ${user.online ? "online-name" : ""} ${isBot ? "bot-member" : ""}">${user.username} ${isSelf ? " (you)" : ""}</span>
                ${detailText}
            </div>
        `;

        if (user.online) {
            onlineMembersList.appendChild(card);
            onlineCountVal++;
        } else {
            offlineMembersList.appendChild(card);
            offlineCountVal++;
        }
    });

    onlineCount.textContent = onlineCountVal;
    offlineCount.textContent = offlineCountVal;
}

function updateChannelBadgeUI(channelName) {
    const channelItems = document.querySelectorAll(".channel-item");
    channelItems.forEach(item => {
        if (item.getAttribute("data-channel") === channelName) {
            const badge = item.querySelector(".unread-badge");
            const count = unreadCounts[channelName];
            if (count > 0) {
                badge.textContent = count > 99 ? "99+" : count;
                badge.classList.remove("hidden");
            } else {
                badge.classList.add("hidden");
            }
        }
    });
}

function updateTypingIndicatorUI() {
    if (activeTypingUsers.size === 0) {
        typingIndicator.innerHTML = "";
        return;
    }

    const list = Array.from(activeTypingUsers);
    let text = "";
    if (list.length === 1) {
        text = `<strong>${list[0]}</strong> is typing`;
    } else if (list.length === 2) {
        text = `<strong>${list[0]}</strong> and <strong>${list[1]}</strong> are typing`;
    } else {
        text = "Several people are typing";
    }

    typingIndicator.innerHTML = `
        <span>${text}</span>
        <span class="typing-dots">
            <span></span>
            <span></span>
            <span></span>
        </span>
    `;
}

function scrollMessagesToBottom() {
    messagesBoard.scrollTop = messagesBoard.scrollHeight;
}

// ==========================================================================
// CHANNEL NAVIGATION
// ==========================================================================

function switchChannel(channelName) {
    if (channelName === activeChannel) return;

    // Reset unread indicator for channel
    activeChannel = channelName;
    unreadCounts[channelName] = 0;
    updateChannelBadgeUI(channelName);

    // Update UI headers
    activeChannelName.textContent = channelName;
    activeChannelDesc.textContent = channelDescriptions[channelName] || `This is the channel description.`;
    messageInput.placeholder = `Message #${channelName}`;

    // Highlight selected channel in list
    document.querySelectorAll(".channel-item").forEach(item => {
        if (item.getAttribute("data-channel") === channelName) {
            item.classList.add("active");
        } else {
            item.classList.remove("active");
        }
    });

    // Clear typing states
    activeTypingUsers.clear();
    updateTypingIndicatorUI();

    // Clear input
    messageInput.value = "";
    isTypingActive = false;

    // Request history for new channel over WS
    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({
            type: "request_history",
            channel: activeChannel
        }));
    }

    // Close sidebars on mobile automatically
    closeMobileSidebars();
}

// ==========================================================================
// USER ACTIONS (Sending Messages, Typing Indicators, Logout)
// ==========================================================================

function handleSendMessage() {
    const text = messageInput.value.trim();
    if (!text) return;

    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({
            type: "message",
            channel: activeChannel,
            message: text
        }));

        // Send stop typing indicator immediately
        sendStopTypingIndicator();
        messageInput.value = "";
        messageInput.focus();
    }
}

function handleTypingEvent(e) {
    if (e.key === "Enter") {
        handleSendMessage();
        return;
    }

    // Trigger typing event only if it's a character input and connection is healthy
    if (socket && socket.readyState === WebSocket.OPEN) {
        if (!isTypingActive) {
            isTypingActive = true;
            socket.send(JSON.stringify({
                type: "typing",
                channel: activeChannel
            }));
        }

        // Reset inactivity timer
        clearTimeout(typingTimeout);
        typingTimeout = setTimeout(() => {
            sendStopTypingIndicator();
        }, 1500);
    }
}

function sendStopTypingIndicator() {
    if (isTypingActive && socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({
            type: "stop_typing"
        }));
        isTypingActive = false;
        clearTimeout(typingTimeout);
    }
}

function logoutUser() {
    if (confirm("Are you sure you want to sign out and leave the chat?")) {
        username = "";
        if (socket) {
            socket.close();
        }
        
        // Reset states
        usernameInput.value = "";
        messageInput.value = "";
        loginError.textContent = "";
        
        // Screen toggle
        loginScreen.classList.remove("hidden");
        chatContainer.classList.add("hidden");
        
        closeMobileSidebars();
    }
}

// ==========================================================================
// MOBILE RESPONSIVENESS AND COLLAPSIBLE SIDEBARS
// ==========================================================================

function toggleChannelsSidebar() {
    channelsSidebar.classList.toggle("open");
    if (channelsSidebar.classList.contains("open")) {
        sidebarOverlay.classList.remove("hidden");
        membersSidebar.classList.remove("open");
    } else {
        sidebarOverlay.classList.add("hidden");
    }
}

function toggleMembersSidebar() {
    membersSidebar.classList.toggle("open");
    if (membersSidebar.classList.contains("open")) {
        sidebarOverlay.classList.remove("hidden");
        channelsSidebar.classList.remove("open");
    } else {
        sidebarOverlay.classList.add("hidden");
    }
}

function closeMobileSidebars() {
    channelsSidebar.classList.remove("open");
    membersSidebar.classList.remove("open");
    sidebarOverlay.classList.add("hidden");
}

// ==========================================================================
// KEYBOARD SHORTCUTS & EVENT LISTENERS
// ==========================================================================

document.addEventListener("DOMContentLoaded", () => {
    
    // Login triggers
    joinBtn.addEventListener("click", () => {
        const val = usernameInput.value.trim();
        if (val) {
            connectWebSocket(val);
        } else {
            loginError.textContent = "Please enter a valid username.";
        }
    });

    usernameInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            joinBtn.click();
        }
    });

    // Chat control triggers
    sendBtn.addEventListener("click", handleSendMessage);
    messageInput.addEventListener("keydown", handleTypingEvent);
    messageInput.addEventListener("blur", sendStopTypingIndicator);
    
    logoutBtn.addEventListener("click", logoutUser);

    // Sidebar Channel triggers
    document.querySelectorAll(".channel-item").forEach(item => {
        item.addEventListener("click", () => {
            const channel = item.getAttribute("data-channel");
            switchChannel(channel);
        });
    });

    // Mobile sidebar toggles
    toggleChannelsBtn.addEventListener("click", toggleChannelsSidebar);
    toggleMembersBtn.addEventListener("click", toggleMembersSidebar);
    sidebarOverlay.addEventListener("click", closeMobileSidebars);

    // Global Key Bindings
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            // Esc key behavior: close sidebars or clear input
            closeMobileSidebars();
            if (document.activeElement === messageInput) {
                messageInput.blur();
            } else if (username) {
                messageInput.focus();
            }
        }
    });
});

// ==========================================================================
// STRING SANITIZATION AND FORMATTING UTILITIES
// ==========================================================================

function escapeHTML(str) {
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function formatTimestamp(tsString) {
    if (!tsString) return "";
    // sqlite timestamp format: YYYY-MM-DD HH:MM:SS
    try {
        const date = new Date(tsString.replace(/-/g, "/"));
        const now = new Date();
        
        const isToday = date.toDateString() === now.toDateString();
        
        const timeOptions = { hour: '2-digit', minute: '2-digit', hour12: true };
        const timePart = date.toLocaleTimeString([], timeOptions);

        if (isToday) {
            return `Today at ${timePart}`;
        } else {
            const datePart = date.toLocaleDateString([], { month: 'short', day: 'numeric' });
            return `${datePart}, ${timePart}`;
        }
    } catch (e) {
        return tsString; // Fallback to raw string
    }
}

function formatRelativeTime(tsString) {
    if (!tsString) return "unknown";
    try {
        const date = new Date(tsString.replace(/-/g, "/"));
        const now = new Date();
        const diffMs = now - date;
        const diffMin = Math.floor(diffMs / 60000);
        
        if (diffMin < 1) return "Just now";
        if (diffMin < 60) return `${diffMin}m ago`;
        
        const diffHrs = Math.floor(diffMin / 60);
        if (diffHrs < 24) return `${diffHrs}h ago`;
        
        const diffDays = Math.floor(diffHrs / 24);
        if (diffDays === 1) return "Yesterday";
        
        return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
    } catch (e) {
        return tsString;
    }
}