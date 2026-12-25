import re,sys,html
t=open(sys.argv[1],errors='ignore').read()
t=re.sub(r'<annotation.*?</annotation>|<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=html.unescape(re.sub(r'<[^>]+>',' ',t));print(re.sub(r'\s+',' ',t))
