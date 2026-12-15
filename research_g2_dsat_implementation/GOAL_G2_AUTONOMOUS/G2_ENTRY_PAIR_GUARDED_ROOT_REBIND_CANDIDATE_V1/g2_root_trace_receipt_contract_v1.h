#ifndef G2_ROOT_TRACE_RECEIPT_CONTRACT_V1_H
#define G2_ROOT_TRACE_RECEIPT_CONTRACT_V1_H

static BOOL g2_receipt_u64_decimal_string(Json *j,int item)
{
    char text[21];size_t i;uint64_t value=0;
    if(!ascii(j,item,text,sizeof(text))||!text[0]||(text[0]=='0'&&text[1]))return FALSE;
    for(i=0;text[i];++i){unsigned d=(unsigned)(text[i]-'0');
        if(d>9||value>(UINT64_MAX-d)/10)return FALSE;value=value*10+d;}
    return TRUE;
}

/* Called only for a successful Root receipt. Failed and partial receipts stay
   available to the independent evidence owner and are never promoted here. */
static BOOL g2_validate_root_trace_receipt(const char *body,size_t bytes)
{
    G2ReceiptField fields[]={{"trace_guard",NULL,0},{"ROOT_image_capture_failure",NULL,0},
                             {"native_backing_returns",NULL,0}};
    uint64_t limit,backing_limit,backing_count,refusal_count,first,phase,reason;
    uint64_t source_op,parent_op,seen=0,parents=0,sources=0;
    int rows,row;
    if(!body||!g2_receipt_capture(body,bytes,fields,_countof(fields))||
       fields[1].length!=4||memcmp(fields[1].body,"null",4))return FALSE;
    if(!g2_receipt_parse(&fields[0],&C.dj)||C.dj.tokens[0].type!=JT_OBJECT||
       !number_member(&C.dj,0,"limit",&limit)||limit!=704||
       !number_member(&C.dj,0,"backing_limit",&backing_limit)||backing_limit!=18||
       !number_member(&C.dj,0,"backing_count",&backing_count)||backing_count>18||
       !number_member(&C.dj,0,"count",&refusal_count)||refusal_count!=0||
       !number_member(&C.dj,0,"first_op",&first)||first!=0||
       !number_member(&C.dj,0,"phase",&phase)||phase!=0||
       !number_member(&C.dj,0,"reason",&reason)||reason!=0||
       !g2_receipt_false(&C.dj,0,"refused")||!g2_receipt_false(&C.dj,0,"overflow"))return FALSE;
    if(!g2_receipt_parse(&fields[2],&C.dj)||C.dj.tokens[0].type!=JT_OBJECT||
       !number_member(&C.dj,0,"source_op",&source_op)||source_op!=(uint64_t)G2_OP_SAME_BACKING||
       !number_member(&C.dj,0,"parent_op",&parent_op)||parent_op!=(uint64_t)(O_LAST+114))return FALSE;
    rows=member(&C.dj,0,"rows");
    if(rows<0||C.dj.tokens[rows].type!=JT_ARRAY)return FALSE;
    for(row=rows+1;row<C.dj.tokens[rows].next;row=C.dj.tokens[row].next){
        int item,part=0;uint64_t op=0,stage=0,status=1,tail=2,error=0;
        if(C.dj.tokens[row].type!=JT_ARRAY||seen>=18)return FALSE;
        for(item=row+1;item<C.dj.tokens[row].next;item=C.dj.tokens[item].next,++part){
            if(part==0&&!integer(&C.dj,item,&op))return FALSE;
            if(part==1&&!integer(&C.dj,item,&tail))return FALSE;
            if(part==2&&!integer(&C.dj,item,&stage))return FALSE;
            if(part==3&&!jeq(&C.dj,item,"0"))return FALSE;
            if(part==4&&(!integer(&C.dj,item,&error)||error>MAXDWORD))return FALSE;
            if(part>=5&&part<=7&&!g2_receipt_u64_decimal_string(&C.dj,item))return FALSE;
            if(part==8&&!integer(&C.dj,item,&status))return FALSE;
        }
        if(part!=9||tail>1||stage!=2||status!=0)return FALSE;
        if(op==source_op)++sources;else if(op==parent_op)++parents;else return FALSE;
        ++seen;
    }
    return seen==backing_count&&sources>=1&&parents==1;
}
#endif
