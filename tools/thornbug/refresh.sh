cd /home/claude/clover && sed 's#https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js#three.min.js#' index.html > test/index.html && rm -rf test/assets && cp -r assets test/
