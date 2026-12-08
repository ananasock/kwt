package mchorse.blockbuster.client.gui.dashboard.panels.recording_editor.animator;

import net.minecraft.nbt.NBTTagCompound;

public class AttachmentTransferTest {
    public static void main(String[] args) {
        String item="{Name:\"item\",Stack:{id:\"minecraft:book\",Count:1b,tag:{display:{Name:\"Notebook\"}}}}";
        NBTTagCompound whole=AttachmentTransfer.readClipboard(item);
        check(whole!=null && whole.func_74775_l("Morph").func_74779_i("Name").equals("item"));
        NBTTagCompound part=AttachmentTransfer.readClipboard("{Limb:\"right_arm\",Morph:"+item+",T:[1f,2f,3f]}");
        check(part!=null && part.func_74779_i("Limb").equals("right_arm") && part.func_150295_c("T",5).func_74745_c()==3);
        NBTTagCompound nested=AttachmentTransfer.readClipboard("{Name:\"blockbuster.steve\",Morph:"+item+"}");
        check(nested.func_74775_l("Morph").func_74779_i("Name").equals("blockbuster.steve"));
        for(String invalid:new String[]{"hello","[1,2]", "{", "{Morph:{}}","{Morph:1}", "{Name:1}"}) {
            check(AttachmentTransfer.readClipboard(invalid)==null);
        }
    }
    private static void check(boolean test) { if(!test) throw new AssertionError(); }
}
