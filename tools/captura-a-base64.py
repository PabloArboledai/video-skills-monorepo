import base64,sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); im.thumbnail((1280,1280))
im.save(sys.argv[2],quality=72)
print(base64.b64encode(open(sys.argv[2],'rb').read()).decode())
