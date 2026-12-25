extends RefCounted
# Follow smooth changes from the image boundary. Estimate a colour palette from the
# connected background, then discard small isolated fragments and crop marks.
static func extract(img: Image) -> Image:
    var w := img.get_width()
    var h := img.get_height()
    var size := w*h
    var rgb := PackedVector3Array()
    var state := PackedByteArray()
    var queue := PackedInt32Array()
    rgb.resize(size)
    queue.resize(size)
    state.resize(size)
    var tail := 0
    for y in h:
        for x in w:
            var k:=w*y+x
            var c:=img.get_pixel(x,y)
            rgb[k]=Vector3(c.r,c.g,c.b)
            if x==0 or y==0 or x==w-1 or y==h-1:
                state[k]=1
                queue[tail]=k
                tail+=1
    var neighbors := PackedInt32Array([1,-1,w,-w])
    var start:=0
    var palette:={}
    while start<tail:
        var k:=queue[start]
        start+=1
        var color:=rgb[k]
        var id:=Vector3i((color*48.).round())
        palette[id]=palette.get(id,0)+1
        for d in neighbors:
            var n:=k+d
            if n<0 or n>=size or state[n]!=0:
                continue
            if color.distance_squared_to(rgb[n])<.0036:
                state[n]=1
                queue[tail]=n
                tail+=1
    for k in size:
        if state[k]==0 and palette.get(Vector3i((rgb[k]*48.).round()),0)>34:
            state[k]=1
    # Seed components only on continuous foreground. This breaks thin rings and shadows.
    var hard:=state.duplicate()
    for k in range(w,size-w):
        if state[k]==0:
            if state[k-w]+state[k+w]+state[k+1]+state[k-1]>=2:
                hard[k]=1
    var result:=Image.create(w,h,false,Image.FORMAT_RGBA8)
    var min_region:=maxi(34,roundi(size*.0035))
    for i in size:
        if hard[i]!=0:
            continue
        start=0
        tail=1
        queue[0]=i
        hard[i]=2
        while start<tail:
            var k:=queue[start]
            start+=1
            for d in neighbors:
                var n:=k+d
                if hard[n]==0:
                    hard[n]=2
                    queue[tail]=n
                    tail+=1
        if tail<min_region:
            continue
        for index in tail:
            var k:=queue[index]
            var x:=k%w
            var y:=floori(float(k)/w)
            result.set_pixel(x,y,img.get_pixel(x,y))
            for d in neighbors:
                var n:=k+d
                if state[n]==0 and hard[n]==1:
                    var xx:=n%w
                    var yy:=floori(float(n)/w)
                    result.set_pixel(xx,yy,img.get_pixel(xx,yy))
    return result
