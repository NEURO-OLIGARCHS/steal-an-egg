-- Canonical unsigned decimal strings. Only bounded limbs and display ratios use doubles.
local N={}
local function trim(s)
    local first=string.find(s,"[1-9]")
    return first and s:sub(first) or "0"
end
function N.read(value)
    if type(value)=="number" and value>=0 and value<math.huge and value==math.floor(value) then
        return string.format("%.0f",value)
    end
    assert(type(value)=="string" and value:match("^%d+$"),"Invalid nonnegative integer")
    return trim(value)
end
function N.less(a,b)
    if #a~=#b then return #a<#b end
    return a<b
end
local function combine(a,b,sign)
    local out={}
    local carry=0
    local len=math.max(#a,#b)
    for k=0,len-1 do
        local x=k<#a and a:byte(#a-k)-48 or 0
        local y=k<#b and b:byte(#b-k)-48 or 0
        local v=x+sign*y+carry
        out[len-k]=string.char(48+v%10)
        carry=math.floor(v/10)
    end
    assert(carry>=0,"Negative balance")
    return trim((carry>0 and "1" or "")..table.concat(out))
end
function N.add(a,b) return combine(a,b,1) end
function N.sub(a,b) return combine(a,b,-1) end
function N.scale(a,mul,div)
    div=div or 1
    assert(mul>=0 and mul<=1e9 and mul%1==0 and div>=1 and div<=1e9 and div%1==0)
    local out={}
    local carry=0
    for i=#a,1,-1 do
        local x=(a:byte(i)-48)*mul+carry
        out[i]=string.char(48+x%10)
        carry=math.floor(x/10)
    end
    local product=tostring(carry)..table.concat(out)
    if div==1 then return trim(product) end
    local remainder=0
    for i=1,#product do
        local x=remainder*10+product:byte(i)-48
        out[i]=string.char(48+math.floor(x/div))
        remainder=x%div
    end
    return trim(table.concat(out))
end
function N.log(a)
    if a=="0" then return 0 end
    local n=math.min(12,#a)
    return math.log10(tonumber(a:sub(1,n)))+#a-n
end
function N.ratio(a,b)
    if a=="0" or b=="0" then return 0 end
    return 10^math.clamp(N.log(a)-N.log(b),-20,20)
end
local units={"K","M","B","T","Qa","Qi","Sx","Sp","Oc","No","Dc","Ud","Dd","Td"}
function N.fmt(a)
    if type(a)=="number" then a=N.read(a) end
    if #a<4 then return a end
    local group=math.floor((#a-1)/3)
    local len=#a-group*3
    local decimals=a:sub(len+1,3):gsub("0+$","")
    return a:sub(1,len)..(decimals=="" and "" or "."..decimals)..(units[group] or ("e"..group*3))
end
return N