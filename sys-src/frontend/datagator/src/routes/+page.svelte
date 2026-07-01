<script lang="ts">
  import { tick } from 'svelte';
  import { marked } from 'marked';
  
  // function to scroll to bottom of the chat window
  let chatContainer: HTMLElement | undefined = $state();
  
  async function scrollToBottom() {
    await tick();
    if(chatContainer) {
      chatContainer.scrollTop = chatContainer.scrollHeight;
    }
  }

  let plotDiv: HTMLElement | undefined = $state();
  let currentPlot = $state<{data: any[], layout: any, config: any} | null>(null);
  $effect(() => {
    if (plotDiv && currentPlot) {
      const plot = currentPlot;
      import('plotly.js-dist-min').then((Plotly) => {
        Plotly.newPlot(plotDiv!, plot.data as any, plot.layout as any, plot.config as any);
      })
    }
  })

  let userinput = $state('');
  let chathistory = $state<{sender: string; text: string; timestamp: string}[]>([]);
  let isThinking = $state(false);
  let menuOpen = $state(false);
  let darkMode = $state(false);
  let menuContainer: HTMLElement | undefined = $state();
  let showLeftColumn = $state(true);
  let showRightColumn = $state(true);

  function toggleLeftColumn() {
    showLeftColumn = !showLeftColumn;
    getGridColSizes();
  }

  function toggleRightColumn() {
    showRightColumn = !showRightColumn;
    getGridColSizes();
  }

  // change the grid column sizes based on which columns are currently collapsed/ open
  let gridCols = $state('grid-cols-[2fr_3fr_2fr]') // default value
  function getGridColSizes(){
    if(showLeftColumn && showRightColumn) {
      gridCols = 'grid-cols-[2fr_3fr_2fr]';
    } else if(showLeftColumn && !showRightColumn) {
      gridCols = 'grid-cols-[2fr_3fr_4rem]';
    } else if(!showLeftColumn && showRightColumn) {
      gridCols = 'grid-cols-[4rem_3fr_2fr]';
    } else {
      gridCols = 'grid-cols-[4rem_3fr_4rem]';
    }
  }

  function handleClickOutside(e: MouseEvent) {
    if (menuContainer && !menuContainer.contains(e.target as Node)) {
      menuOpen = false;
    }
  }
  
  $effect(() => {
    if (menuOpen) {
      document.addEventListener('click', handleClickOutside);
      return () => document.removeEventListener('click', handleClickOutside);
    }
  });

  function toggleDarkMode() {
    darkMode = !darkMode;
    if (darkMode) {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
    else {
      document.documentElement.removeAttribute('data-theme');
    }
  }

  function toggleMenu() {
    menuOpen = !menuOpen;
  }

  async function sendMessage(message: string) {
    /**
     * This function sends the user's message to /route and awaits the response.
     * Both the user's message and the orchestrator's response are saved in the chat history.
     * Auto scrolls to the newest message.
     */
    if(!message.trim()) return; 
    chathistory.push({sender: 'user', text: message, timestamp: new Date().toLocaleTimeString()});
    userinput = ''; // cleanup text field
    scrollToBottom(); //after user message

    isThinking = true;
    try {
      const response = await fetch('http://localhost:8000/route', {
        method: "POST",
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          sender: 'user',
          text: message,
          target: 'orchestrator'
        }),
      });
      const result = await response.json();
      if(result.errors){
        throw new Error(result.errors[0].message);
      }
      console.log('Response received:', result);
      if (result.chart && result.chart.data && result.chart.layout) {
        currentPlot = {
          data: result.chart.data,
          layout: result.chart.layout,
          config: {"responsive": true}
        };
      } 

      chathistory.push({sender: result.sender, text: result.text, timestamp: new Date().toLocaleTimeString()});
      scrollToBottom(); // after response
    }catch(error){
      // save error message in chat history instead of response
      console.error('Connection to Orchestrator failed.', error);
      chathistory.push({sender: 'orchestrator', text: 'There was an error reaching DataGator. Please try again later. We apologize for the inconvenience.', timestamp: new Date().toLocaleTimeString()})
      scrollToBottom();
    }finally{
      isThinking = false;
    }
  }

  // database schema: dictionary with the tablename as key and the values are a dictionary containing the columns with their name, type, and nullability
  let databaseschema = $state<{[tablename: string]: {column: string, type: string, nullable: boolean}[]}>({});
  let databaseconnected = $state(false);
  let openTables = $state<Set<string>>(new Set());

  async function fetchDatabaseSchema(){
    /**
     * This function connects to /route_database and fetches the database schema (the tables and their columns).
     * It is used to fill the left column of the page.
     */
    try {
      const response = await fetch('http://localhost:8000/route_database')
      if(response.ok){
        databaseschema = await response.json();
        console.log('Database schema fetched successfully');
        databaseconnected = true;
      } else {
        databaseconnected = false;
        throw new Error(`Failed to fetch database schema: ${response.status}`);
      }
    } catch (error) {
      console.error('Failed to fetch database schema', error);
    }
  }

  function toggleTable(tablename: string){
    /**
     * This function toggles whether a table is open (column information displayed) or closed (column information collapsed).
     * It takes the tablename of the table that is supposed to close/open.
     */
    const updated = new Set(openTables);
    if(updated.has(tablename)){
      updated.delete(tablename);
    } else {
      updated.add(tablename);
    }
    openTables = updated;
  }

  // fetch the Database Schema when the website is created for the first time
  $effect(() => {
    fetchDatabaseSchema();
  })
  
</script>


<div class="grid {gridCols} h-screen overflow-hidden">
  <!-- Tree view of data-->
  <!-- First list shows the tables available. Clicking on a table name opens a secondary list of columns in that table with their corresponding type and nullability. -->
  <div class={showLeftColumn ? "h-full flex flex-col bg-[var(--bg_sidebar_color)] p-8 overflow-y-auto border-[var(--border_color)]" :
  "h-full flex flex-col bg-[var(--bg_sidebar_color)] p-2 overflow-y-auto border-[var(--border_color)]"}>
    <!-- collapse left column on button click -->
    <div class={showLeftColumn ? "flex justify-end" : "flex justify-start"}>
      <button class="cursor-pointer border-none bg-transparent p-0 overflow-hidden" onclick={() => toggleLeftColumn()}>
        <img class="drop-shadow-[0px_1000px_0_var(--primary_color)] -translate-y-[1000px]" width="40" height="40" src={showLeftColumn ? "https://img.icons8.com/ios/50/open-pane.png" : "https://img.icons8.com/ios/50/close-pane.png"} alt={showLeftColumn ? "open-pane" : "close-pane"}/>
      </button>
    </div>
    <div class="flex-grow overflow-y-auto pr-1">
      {#if showLeftColumn}
        <h1 class="text-2xl text-(--primary_color) mb-4"><strong>Tables in Database:</strong></h1>
        <!-- Display Error message if the database has no connetion. -->
        {#if !databaseconnected}
          <div class="rounded-2xl px-4 py-2 bg-(--orange_color) text-(--primary_color)">
            Sorry, we are currently unable to reach the database. Our team is working hard to fix this.
          </div>
        {/if}
        <!-- File System like Tree View of the Database Tables -->
        <ul class="list-disc">
          {#each Object.entries(databaseschema) as table}
            <!-- button icon changes whether table information is collapsed or not -->
            <li class="mb-2">
              <button class="text-xl text-(--primary_color) cursor-pointer border-none bg-transparent p-0" onclick={() => toggleTable(table[0])}>
                {#if !openTables.has(table[0])}➤ <strong>{table[0]}</strong>{/if}
                {#if openTables.has(table[0])}▼ <strong>{table[0]}</strong>{/if}
              </button>

              <!-- if the table is opened -> iterate over the table's columns and display them with their information below the table name-->
              {#if openTables.has(table[0])}
                <ul class="list-disc pl-12">
                  {#each table[1] as column}
                    <li class="text-(--primary_color) text-xl mb-2"> <strong>{column.column}:</strong> {column.type}, {column.nullable ? 'nullable' : 'required'}</li>
                  {/each}
                </ul>
              {/if}
            </li>
          {/each}
        </ul>
      {/if}

    </div>
  </div>


<!-- Chat interface -->
  <div class="h-full flex flex-col bg-[var(--bg_main_color)] p-8 overflow-hidden border-x-2 border-[var(--border_color)]">
    <!-- Chat Display: chat bubbles on the left and right depending on who sent the message (user vs. DataGator) -->
    <div bind:this={chatContainer} class="flex-grow overflow-y-auto pr-1">
      {#each chathistory as msg}
        <div class={msg.sender ==='user' ? 'flex justify-end mb-2' : 'flex justify-start mb-2'}>
          <!-- User chat bubble -->
          {#if msg.sender ==='user'}
            <div class='rounded-2xl px-4 py-2 bg-(--primary_color) text-(--bg_main_color) max-w-[85%] wrap-break-words'>
              <strong>You</strong><br>
              {msg.text}
            </div>
          <!-- DataGator chat bubble: renders the markdown reply as html -->
          {:else}
            <div class='rounded-2xl px-4 py-2 bg-(--accent_color) text-(--bg_main_color) max-w-[85%] wrap-break-words'>
              <strong>DataGator</strong><br>
              {@html marked.parse(msg.text)}
            </div>
          {/if}
        </div>
        <div class={msg.sender ==='user' ? 'flex justify-end mb-2 opacity-50 text-(--primary_color)' : 'flex justify-start mb-2 opacity-50 text-(--accent_color)'}>{msg.timestamp}</div>
      {/each}
      {#if isThinking}
        <div class="flex justify-start mt-2">
          <div class="rounded-2x1 px-4 py-2 bg-[var(--orange_color)] text-white">
          DataGator is thinking...
          </div>
        </div>
      {/if}
    </div>

    <!-- User Text Input Field -->
    <div bind:this={menuContainer} class="flex items-end border-4 border-[var(--accent_color)] rounded-[1.5rem] py-3 px-5 gap-4 relative flex-shrink-0 shadow-xl">
      <button 
        class="text-2xl text-[var(--primary_color)] cursor-pointer border-none bg-transparent p-0 mb-1 relative"
        onclick={toggleMenu}
      >
      ☰
      </button>

      <!-- Dropdown Menu -->
      {#if menuOpen}
        <div class="absolute bottom-full left-0 mb-2 w-64 bg-[var(--bg_main_color)] border-2 border-[var(--accent_color)] rounded-2xl shadow-md z-50 p-6">
          <!-- Menu Item: Dark Mode Toggle -->
          <div class="flex items-center justify-between">
            <span class="text-[var(--primary_color)] font-medium text-lg">Dark Mode</span>
            <!-- Toggle Switch -->
            <button
              onclick={() => toggleDarkMode()}
              title="Toggle dark mode"
              class={`relative inline-flex w-14 h-8 rounded-full transition-colors ${
                darkMode ? 'bg-[var(--orange_color)]' : 'bg-[var(--accent_color)]'
              }`}
            >
              <span
                class={`absolute top-1 left-1 w-6 h-6 bg-white rounded-full transition-transform ${
                  darkMode ? 'translate-x-6' : 'translate-x-0'
                }`}
              ></span>
            </button>
          </div>
        </div>
      {/if}
      
      <!-- Input text field recalculates size whenever text gets written (through oninput); pressing Enter also sends the message-->
      <textarea 
        placeholder="Write a message..." 
        rows="1"
        oninput={(e) => { 
          const target = e.currentTarget; 
          target.style.height = 'auto'; 
          target.style.height = `${target.scrollHeight}px`; 
        }}
        onkeydown={(e) => {
          if (e.key === 'Enter') {
            sendMessage(userinput);
            e.preventDefault();
          }
        }}
        disabled={isThinking}
        bind:value={userinput}
        class="flex-grow border-none bg-transparent text-xl text-[var(--primary_color)] focus:ring-0 placeholder:text-[var(--accent_color)]/70 resize-none max-h-32 overflow-y-auto outline-none py-1"
      ></textarea>
      
      <button class="text-2xl text-[var(--primary_color)] cursor-pointer border-none bg-transparent p-0" data-testid="send-button" onclick={() => sendMessage(userinput)} disabled={isThinking}>
        ➤
      </button>
    </div>
  </div>


  <!-- Plot Column -->
  <div class={showRightColumn ? "h-full flex flex-col bg-[var(--bg_sidebar_color)] p-8 overflow-y-auto" :
  "h-full flex flex-col bg-[var(--bg_sidebar_color)] p-2 overflow-y-auto"}>
    <!-- collapse right column on button click -->
    <div class={showRightColumn ? "flex justify-start" : "flex justify-end"}>
      <button class="cursor-pointer border-none bg-transparent p-0 overflow-hidden" onclick={() => toggleRightColumn()}>
        <img class="drop-shadow-[0px_1000px_0_var(--primary_color)] -translate-y-[1000px]" width="40" height="40" src={showRightColumn ? "https://img.icons8.com/ios/50/close-pane.png" : "https://img.icons8.com/ios/50/open-pane.png"} alt={showRightColumn ? "open-pane" : "close-pane"}/>
      </button>
    </div>
    {#if showRightColumn}
      <h1 class="text-2xl text-(--primary_color) mb-4"><strong>Plots created by DataGator:</strong></h1>
      {#if currentPlot}
        <div bind:this={plotDiv}></div>
      {/if}
    {/if}
  </div>
</div>