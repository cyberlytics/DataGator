<script lang="ts">
  let userinput = $state('');
  let chatmessages = $state<{sender: string; text: string}[]>([]);

   async function sendMessage(message: string){
     /**
      *
      */
    try {
      const response = await fetch('http://localhost:8000/route_test', {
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
      console.log('Response received:', result.text);
      chatmessages.push({sender: 'user', text: message}); // only add user message after sending worked
      chatmessages.push({sender: result.sender, text: result.text})
      userinput = ''; // cleanup text field
    }catch(error){
      console.error('Failed to send Message', error);
    }
  }
</script>


<div class="grid grid-cols-[2fr_3fr_2fr] gap-6 h-[calc(100vh-3rem)]">
   <!-- Tree view of data -->
  <div class="text-white">
    <h2>Column 1</h2>
  </div>
  
<!-- Chat interface -->
  <div class="flex flex-col bg-[var(--white_background)] rounded-[2rem] p-8">
    <!-- Chat Display -->
    <div class="flex-grow">
      {#each chatmessages as msg}
        <div class={msg.sender ==='user' ? 'flex justify-end' : 'flex justify-start'}>
          <div class={msg.sender ==='user' ? 'rounded-2xl px-4 py-2 bg-(--navy) text-(--white_background)' : 'rounded-2xl px-4 py-2 bg-(--light_blue) text-(--white_background)'}>
            <strong>{msg.sender}</strong><br>
            {msg.text}
          </div>
        </div>
      {/each}
    </div>

    <!-- User Text Input Field -->
    <div class="flex items-end border-4 border-[var(--light_blue)] rounded-[1.5rem] py-3 px-5 gap-4">
      <button class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0 mb-1">
      ☰
      </button>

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
        bind:value={userinput}
        class="flex-grow border-none bg-transparent text-xl text-[var(--navy)] focus:ring-0 placeholder:text-[var(--light_blue)]/70 resize-none max-h-32 overflow-y-auto outline-none py-1"
      ></textarea>
      
      <button class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0" onclick={() => sendMessage(userinput)}>
        ➤
      </button>
    </div>
  </div>

  <!-- Data visibility -->
  <div class="text-white">
    <h2>Column 3</h2>
  </div>
</div>