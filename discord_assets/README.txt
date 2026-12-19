How to make Discord show "Playing Skiddy" with the SK cover
1. Go to https://discord.com/developers/applications -> New Application -> name it:  Skiddy
   (this name is the title Discord shows after "Playing")
2. Copy the Application ID (General Information).
3. (DONE) CLIENT_ID in DiscordIPC.java is already set to 1579379214652801036.
4. Rich Presence -> Art Assets -> Add Image: upload skiddy_logo.png from this folder
   and name the asset exactly:  skiddy_logo
   (must match LARGE_IMAGE_KEY in DiscordPresence.java; assets can take a few minutes to appear)
5. Rebuild with build.bat
